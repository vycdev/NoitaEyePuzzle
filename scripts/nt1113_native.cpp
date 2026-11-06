// NAMETREE1113: complete puzzle naming enumeration; language never prunes.
#include <algorithm>
#include <array>
#include <bitset>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <vector>
using namespace std;
constexpr int N=83,B=9;
using Mask=bitset<N>;
struct Node {array<array<uint8_t,N>,B> deck{};array<int,B> pos{};array<int,N> name{};Mask used;};
struct Prepared {bool legal=false,leaf=false;int glyph=-1,body=-1;array<Mask,N> dom;vector<int> sites;};
struct Result {array<int,N> name;vector<vector<int>> pt;double score;};
int n,A,nb,look,lang,topk,allflag,probes;uint64_t cap,seed;int act[2][N];vector<vector<int>> ct;vector<int> observed;vector<double>lm;size_t off[6];vector<Result>top;vector<array<int,N>>allnames;bool capped=false,truthseen=false;array<int,N> truth;bool hastruth=false;uint64_t nodes=0,leaves=0,hallfails=0,domainfails=0;array<uint64_t,N+1> visits{},legaldepth{},branchsum{},leafdepth{};
void step(array<uint8_t,N>&d,int parity){auto old=d;for(int s=0;s<n;s++)d[s]=old[act[parity][s]];}
bool advance(Node&x){for(int b=0;b<nb;b++)while(x.pos[b]<int(ct[b].size())){int g=ct[b][x.pos[b]];if(x.name[g]<0)break;int r=0;while(r<A&&x.deck[b][r]!=x.name[g])r++;if(r==A)return false;step(x.deck[b],r%2);x.pos[b]++;}return true;}
bool augment(int g,const array<Mask,N>&dom,array<int,N>&matched,Mask&seen){for(int s=0;s<n;s++)if(dom[g][s]&&!seen[s]){seen.set(s);if(matched[s]<0||augment(matched[s],dom,matched,seen)){matched[s]=g;return true;}}return false;}
bool hall(const Node&x,const array<Mask,N>&dom){array<int,N>matched;matched.fill(-1);vector<int>gs;for(int g=0;g<n;g++)if(x.name[g]<0)gs.push_back(g);sort(gs.begin(),gs.end(),[&](int g,int h){return dom[g].count()<dom[h].count();});for(int g:gs){Mask seen;if(!augment(g,dom,matched,seen))return false;}return true;}
Prepared prepare(Node&x){Prepared p;if(!advance(x))return p;Mask free;for(int s=0;s<n;s++)if(!x.used[s])free.set(s);for(int g=0;g<n;g++){if(x.name[g]<0)p.dom[g]=free;else p.dom[g].set(x.name[g]);}
 if(look){bool changed=true;while(changed){changed=false;for(int b=0;b<nb;b++){auto d=x.deck[b];for(int t=x.pos[b];t<int(ct[b].size());t++){int g=ct[b][t];Mask bank;int paritymask=0;for(int r=0;r<A;r++)bank.set(d[r]);Mask dd=p.dom[g]&bank;if(dd.none()){domainfails++;return p;}if(dd!=p.dom[g]){p.dom[g]=dd;changed=true;}for(int r=0;r<A;r++)if(dd[d[r]])paritymask|=1<<(r%2);if(paritymask==3)break;step(d,paritymask==1?0:1);}}}
 if(!hall(x,p.dom)){hallfails++;return p;}}
 int bestt=1000000;for(int b=0;b<nb;b++)if(x.pos[b]<int(ct[b].size())&&x.pos[b]<bestt){bestt=x.pos[b];p.body=b;p.glyph=ct[b][x.pos[b]];}
 p.legal=true;if(p.glyph<0){p.leaf=true;return p;}
 int b=p.body,g=p.glyph;for(int r=0;r<A;r++){int s=x.deck[b][r];if(!x.used[s]&&p.dom[g][s])p.sites.push_back(s);}if(p.sites.empty()){p.legal=false;return p;}
 // Child order uses only the current frontier's selector conditional.
 if(lang){uint32_t ctx=0;auto d=array<uint8_t,N>{};iota(d.begin(),d.begin()+n,0);for(int t=0;t<x.pos[b];t++){int gg=ct[b][t],r=0;while(r<A&&d[r]!=x.name[gg])r++;ctx=(ctx*27+r)%531441;step(d,r%2);}auto score=[&](int s){int r=0;while(x.deck[b][r]!=s)r++;return lm[off[min(x.pos[b]+1,5)]+ctx*27+r];};stable_sort(p.sites.begin(),p.sites.end(),[&](int s,int t){return score(s)>score(t);});}return p;
}
array<int,N> complete(array<int,N>a){Mask used;for(int g=0;g<n;g++)if(a[g]>=0)used.set(a[g]);int s=0;for(int g=0;g<n;g++)if(a[g]<0){while(used[s])s++;a[g]=s;used.set(s);}return a;}
vector<vector<int>> decode(const array<int,N>&name){vector<vector<int>>pt(nb);for(int b=0;b<nb;b++){array<int,N>d{};for(int g=0;g<n;g++)d[name[g]]=g;for(int g:ct[b]){int r=0;while(r<A&&d[r]!=g)r++;if(r==A)throw runtime_error("illegal complete naming");pt[b].push_back(r);auto old=d;for(int s=0;s<n;s++)d[s]=old[act[r%2][s]];}}return pt;}
double score(const vector<vector<int>>&pt){double z=0;if(lang)for(const auto&row:pt){uint32_t ctx=0;for(int t=0;t<int(row.size());t++){z+=lm[off[min(t+1,5)]+ctx*27+row[t]];ctx=(ctx*27+row[t])%531441;}}return z;}
bool lessresult(const Result&a,const Result&b){if(a.score!=b.score)return a.score>b.score;if(a.pt!=b.pt)return a.pt<b.pt;return a.name<b.name;}
void dfs(Node x,int depth){if(nodes>=cap){capped=true;return;}nodes++;visits[depth]++;Prepared p=prepare(x);if(!p.legal)return;legaldepth[depth]++;if(p.leaf){leaves++;leafdepth[depth]++;auto name=complete(x.name);if(allflag)allnames.push_back(name);if(hastruth){bool same=true;for(int g:observed)same&=name[g]==truth[g];truthseen|=same;}if(topk){auto pt=decode(name);top.push_back({name,pt,score(pt)});sort(top.begin(),top.end(),lessresult);if(int(top.size())>topk)top.resize(topk);}return;}branchsum[depth]+=p.sites.size();for(int s:p.sites){Node y=x;y.name[p.glyph]=s;y.used.set(s);dfs(y,depth+1);if(capped)return;}}
int main(int argc,char**argv){try{if(argc!=4)throw runtime_error("usage input output selector");auto start=chrono::steady_clock::now();ifstream f(argv[1]);int supplied;f>>n>>A>>nb>>cap>>look>>lang>>topk>>allflag>>probes>>seed>>supplied>>hastruth;if(!f||n<1||n>N||A<1||A>27||nb<1||nb>B)throw runtime_error("bad header");for(auto&u:act)for(int s=0;s<n;s++)f>>u[s];ct.resize(nb);Mask seen;for(auto&row:ct){int l;f>>l;row.resize(l);for(int&g:row){f>>g;if(g<0||g>=n)throw runtime_error("bad glyph");seen.set(g);}}for(int g=0;g<n;g++)if(seen[g])observed.push_back(g);Node root;root.name.fill(-1);for(int b=0;b<nb;b++)iota(root.deck[b].begin(),root.deck[b].begin()+n,0);if(supplied){for(int g=0;g<n;g++){int s;f>>s;if(s<0||s>=n||root.used[s])throw runtime_error("bad supplied naming");root.name[g]=s;root.used.set(s);}}if(hastruth)for(int g=0;g<n;g++)f>>truth[g];if(!f)throw runtime_error("truncated input");size_t size=0,power=1;for(int k=1;k<=5;k++){power*=27;off[k]=size;size+=power;}if(lang){lm.resize(size);ifstream tab(argv[3],ios::binary);tab.read((char*)lm.data(),size*sizeof(double));if(!tab)throw runtime_error("missing table");}
 dfs(root,0);auto exactend=chrono::steady_clock::now();auto failhall=hallfails,faildomain=domainfails;mt19937_64 rng(seed);long double sum=0,sumsq=0,lsum=0,lsumsq=0;uint64_t hits=0;array<long double,N+1>probelegal{};for(int k=0;k<probes;k++){Node x=root;long double weight=1,estimate=0,leafestimate=0;for(int depth=0;depth<=n;depth++){estimate+=weight;Prepared p=prepare(x);if(!p.legal)break;probelegal[depth]+=weight;if(p.leaf){leafestimate=weight;hits++;break;}weight*=p.sites.size();int s=p.sites[uniform_int_distribution<size_t>(0,p.sites.size()-1)(rng)];x.name[p.glyph]=s;x.used.set(s);}sum+=estimate;sumsq+=estimate*estimate;lsum+=leafestimate;lsumsq+=leafestimate*leafestimate;}
 long double mult=1;for(int k=2;k<=n-int(observed.size());k++)mult*=k;
 ofstream o(argv[2]);o<<setprecision(17);o<<"{\"status\":\""<<(capped?"CAPPED":leaves?"COMPLETE":"EMPTY")<<"\",\"nodes\":"<<nodes<<",\"complete_leaves\":"<<leaves<<",\"full_naming_count\":"<<leaves*mult<<",\"unused_factorial\":"<<mult<<",\"truth_seen\":"<<(truthseen?"true":"false")<<",\"seconds\":"<<chrono::duration<double>(exactend-start).count()<<",\"probe_seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-exactend).count()<<",\"hall_failures\":"<<failhall<<",\"domain_failures\":"<<faildomain<<",\"probes\":"<<probes<<",\"probe_leaf_hits\":"<<hits;
 auto est=[&](const char*key,long double s,long double ss){long double mean=probes?s/probes:0,se=probes>1?sqrt(max((long double)0,(ss-s*s/probes)/(probes-1)/probes)):0;o<<",\""<<key<<"\":"<<mean<<",\""<<key<<"_se\":"<<se;};est("estimated_nodes",sum,sumsq);est("estimated_leaves",lsum,lsumsq);o<<",\"depth_profile\":[";for(int d=0;d<=int(observed.size());d++){if(d)o<<',';o<<"{\"depth\":"<<d<<",\"visited\":"<<visits[d]<<",\"legal\":"<<legaldepth[d]<<",\"children\":"<<branchsum[d]<<",\"leaves\":"<<leafdepth[d]<<",\"probe_legal_estimate\":"<<(probes?probelegal[d]/probes:0)<<'}';}o<<"],\"all_namings\":[";for(size_t k=0;k<allnames.size();k++){if(k)o<<',';o<<'[';for(int g=0;g<n;g++){if(g)o<<',';o<<allnames[k][g];}o<<']';}o<<"],\"top\":[";for(size_t k=0;k<top.size();k++){if(k)o<<',';auto&r=top[k];o<<"{\"score\":"<<r.score<<",\"inverse_naming\":[";for(int g=0;g<n;g++){if(g)o<<',';o<<r.name[g];}o<<"],\"plaintext\":[";for(int b=0;b<nb;b++){if(b)o<<',';o<<'[';for(size_t t=0;t<r.pt[b].size();t++){if(t)o<<',';o<<r.pt[b][t];}o<<']';}o<<"]}";}o<<"]}\n";
 }catch(const exception&e){cerr<<e.what()<<'\n';return 2;}return 0;}
