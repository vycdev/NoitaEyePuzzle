// Opening-crib puzzle naming consumer. Language never prunes.
#include <algorithm>
#include <array>
#include <bitset>
#include <chrono>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
constexpr int N=83,B=9;
using Mask=bitset<N>;
struct Node{array<array<uint8_t,N>,B> deck{};array<int,B> pos{};array<int,N> name{};Mask used;};
struct Prepared{bool legal=false,leaf=false;int glyph=-1,body=-1;array<Mask,N> dom;vector<int> sites;};
int n,A,nb,look,act[2][N];vector<vector<int>>ct,crib;vector<array<int,N>>keys;
uint64_t nodes,leaves,hallfails,domainfails,cap;bool capped;string reason;
chrono::steady_clock::time_point began;double seconds;
bool stop(){if(capped)return true;if(chrono::duration<double>(chrono::steady_clock::now()-began).count()>=seconds){capped=true;reason="TIME";return true;}return false;}
void step(array<uint8_t,N>&d,int parity){auto old=d;for(int s=0;s<n;s++)d[s]=old[act[parity][s]];}
int supplied(int b,int t){return t<int(crib[b].size())?crib[b][t]:-1;}
bool advance(Node&x){for(int b=0;b<nb;b++)while(x.pos[b]<int(ct[b].size())){if((x.pos[b]&31)==0&&stop())return false;int g=ct[b][x.pos[b]];if(x.name[g]<0)break;int r=0;while(r<A&&x.deck[b][r]!=x.name[g])r++;if(r==A||(supplied(b,x.pos[b])>=0&&r!=supplied(b,x.pos[b])))return false;step(x.deck[b],r%2);x.pos[b]++;}return true;}
bool augment(int g,const array<Mask,N>&dom,array<int,N>&matched,Mask&seen){for(int s=0;s<n;s++)if(dom[g][s]&&!seen[s]){seen.set(s);if(matched[s]<0||augment(matched[s],dom,matched,seen)){matched[s]=g;return true;}}return false;}
bool hall(const Node&x,const array<Mask,N>&dom){array<int,N>matched;matched.fill(-1);vector<int>gs;for(int g=0;g<n;g++)if(x.name[g]<0)gs.push_back(g);sort(gs.begin(),gs.end(),[&](int g,int h){return dom[g].count()<dom[h].count();});for(int g:gs){if(stop())return false;Mask seen;if(!augment(g,dom,matched,seen))return false;}return true;}
Prepared prepare(Node&x){Prepared p;if(!advance(x))return p;Mask free;for(int s=0;s<n;s++)if(!x.used[s])free.set(s);for(int g=0;g<n;g++){if(x.name[g]<0)p.dom[g]=free;else p.dom[g].set(x.name[g]);}
 if(look){bool changed=true;while(changed){if(stop())return p;changed=false;for(int b=0;b<nb;b++){auto d=x.deck[b];for(int t=x.pos[b];t<int(ct[b].size());t++){if((t&31)==0&&stop())return p;int g=ct[b][t],c=supplied(b,t);Mask bank;int paritymask=0;if(c>=0)bank.set(d[c]);else for(int r=0;r<A;r++)bank.set(d[r]);Mask dd=p.dom[g]&bank;if(dd.none()){domainfails++;return p;}if(dd!=p.dom[g]){p.dom[g]=dd;changed=true;}for(int r=0;r<A;r++)if(dd[d[r]])paritymask|=1<<(r%2);if(paritymask==3)break;step(d,paritymask==1?0:1);}}}
 if(!hall(x,p.dom)){hallfails++;return p;}}
 int bestt=1000000;for(int b=0;b<nb;b++)if(x.pos[b]<int(ct[b].size())&&x.pos[b]<bestt){bestt=x.pos[b];p.body=b;p.glyph=ct[b][x.pos[b]];}
 p.legal=true;if(p.glyph<0){p.leaf=true;return p;}
 int b=p.body,g=p.glyph,c=supplied(b,x.pos[b]);for(int r=0;r<A;r++){int s=x.deck[b][r];if((c<0||r==c)&&!x.used[s]&&p.dom[g][s])p.sites.push_back(s);}if(p.sites.empty())p.legal=false;return p;
}
array<int,N> complete(array<int,N>a){Mask used;for(int g=0;g<n;g++)if(a[g]>=0)used.set(a[g]);int s=0;for(int g=0;g<n;g++)if(a[g]<0){while(used[s])s++;a[g]=s;used.set(s);}return a;}
void dfs(Node x){if(stop())return;if(nodes>=cap){capped=true;reason="NODES";return;}nodes++;auto p=prepare(x);if(!p.legal)return;if(p.leaf){if(keys.size()>=100000){capped=true;reason="KEY_STORAGE";return;}leaves++;keys.push_back(complete(x.name));return;}for(int s:p.sites){Node y=x;y.name[p.glyph]=s;y.used.set(s);dfs(y);if(capped)return;}}
bool apply_prefixes(Node&root){for(int b=0;b<nb;b++){array<uint8_t,N>d{};iota(d.begin(),d.begin()+n,0);for(int t=0;t<int(crib[b].size())&&crib[b][t]>=0;t++){int c=crib[b][t],g=ct[b][t],s=d[c];if(root.name[g]>=0){if(root.name[g]!=s)return false;}else{if(root.used[s])return false;root.name[g]=s;root.used.set(s);}step(d,c%2);}}return true;}
int main(){try{ios::sync_with_stdio(false);cin.tie(nullptr);int blocks;cin>>blocks;for(int block=0;block<blocks;block++){cin>>n>>A>>nb;if(!cin||n<1||n>N||A<1||A>27||A>n||nb<1||nb>B)throw runtime_error("bad model");for(auto&u:act){Mask seen;for(int s=0;s<n;s++){cin>>u[s];if(u[s]<0||u[s]>=n||seen[u[s]])throw runtime_error("bad action");seen.set(u[s]);}}
 ct.assign(nb,{});for(auto&row:ct){int l;cin>>l;row.resize(l);for(int&g:row){cin>>g;if(g<0||g>=n)throw runtime_error("bad glyph");}}
 int jobs;cin>>jobs;for(int job=0;job<jobs;job++){string label;int fixed;cin>>label>>seconds>>cap>>look>>fixed;crib.assign(nb,{});for(int b=0;b<nb;b++){int l;cin>>l;if(l<0||l>int(ct[b].size()))throw runtime_error("bad crib length");crib[b].resize(l);for(int&c:crib[b]){cin>>c;if(c< -1||c>=A)throw runtime_error("bad crib rank");}}
 Node root;root.name.fill(-1);for(int b=0;b<nb;b++)iota(root.deck[b].begin(),root.deck[b].begin()+n,0);if(fixed){for(int g=0;g<n;g++){int s;cin>>s;if(s<0||s>=n||root.used[s])throw runtime_error("bad fixed naming");root.name[g]=s;root.used.set(s);}}if(!cin)throw runtime_error("truncated input");
 keys.clear();nodes=leaves=hallfails=domainfails=0;capped=false;reason="";began=chrono::steady_clock::now();bool consistent=apply_prefixes(root);if(consistent)dfs(root);double elapsed=chrono::duration<double>(chrono::steady_clock::now()-began).count();
 cout<<setprecision(17)<<"{\"label\":\""<<label<<"\",\"status\":\""<<(capped?"CAPPED":leaves?"COMPLETE":"EMPTY")<<"\",\"reason\":\""<<reason<<"\",\"nodes\":"<<nodes<<",\"canonical_leaves\":"<<leaves<<",\"hall_failures\":"<<hallfails<<",\"domain_failures\":"<<domainfails<<",\"seconds\":"<<elapsed<<",\"keys\":[";
 for(size_t k=0;k<keys.size();k++){if(k)cout<<',';cout<<"{\"inverse_naming\":[";for(int g=0;g<n;g++){if(g)cout<<',';cout<<keys[k][g];}cout<<"]}";}cout<<"]}\n"<<flush;
 }}if(!cin)throw runtime_error("bad stream");}catch(const exception&e){cerr<<e.what()<<'\n';return 2;}return 0;}
