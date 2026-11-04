// Conflict-directed positional crib consumer for the Noita card puzzle.
#include <algorithm>
#include <array>
#include <bitset>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <set>
#include <vector>
#include <cstring>
using namespace std;
constexpr int NN=83,BB=9,LL=150,CC=256;
using Mask=bitset<CC>;
struct State{int16_t q[NN],iq[NN];uint8_t d[BB][NN],text[BB][LL];int t[BB],errors[BB];};
struct Interval{int b,s,t;Mask support;};
int N,A,B,base,mode,fault,limit,skip,budget,orth,w[4],fixedq[NN],rs[30],rl[NN],gid[BB][LL],ng=0,gb[CC],rep[CC];
double cap;vector<int>dom[4],ct[BB],crib[BB],freeletters[30];vector<uint8_t>actions;uint8_t P[30][NN];
int role1020=0,c01020[BB]{};
void reset1020(uint8_t*d,int b){iota(d,d+N,0);if(role1020==1)copy(P[c01020[b]%A],P[c01020[b]%A]+N,d);}
vector<int> any1020;vector<int>& choices1020(int c){return c<0?any1020:freeletters[c];}
vector<Interval> intervals;set<Mask,bool(*)(const Mask&,const Mask&)> visited([](const Mask&a,const Mask&b){for(int k=CC-1;k>=0;k--)if(a[k]!=b[k])return a[k]<b[k];return false;});
set<vector<int>> emitted;set<array<int,4>> legalwords;Mask relaxed,trace;
uint64_t nodes=0,words=0,hits=0,branches=0,prefixreject=0,masks=0,boundchecks=0,boundprunes=0,rootprunes=0,oracles=0,presteps=0,intervalconflicts=0,cores=0,corebits=0,namingentries=0;
bool stopped=false,limited=false;chrono::steady_clock::time_point started;
double seconds(){return chrono::duration<double>(chrono::steady_clock::now()-started).count();}
bool timeout(){if(seconds()>=cap){stopped=true;return true;}return false;}
int cls(int a){if(a<0)return -1;if(fault==3&&a==1)return 0;if(!orth)return a;if(a==22)return 21;if(a==10)return 2;if(A==30){if(a==26||a==28)return 0;if(a==27)return 14;}return a;}
int cost(int x,int y){return x<0?0:cls(x)!=cls(y);}
bool cardbind(State&s,int y,int p){if(s.q[y]>=0)return s.q[y]==p;if(s.iq[p]>=0)return false;s.q[y]=p;s.iq[p]=y;return true;}
void advance(State&s,int b,int a){int t=s.t[b];if(t<(int)crib[b].size()&&!(fault==2&&rep[gid[b][t]]!=b))s.errors[b]+=cost(crib[b][t],a);s.text[b][s.t[b]++]=a;uint8_t tmp[NN];for(int p=0;p<N;p++)tmp[p]=s.d[b][P[a][p]];copy(tmp,tmp+N,s.d[b]);}
void emit(State s){vector<int>labels,sites;for(int y=0;y<N;y++)if(s.q[y]<0)labels.push_back(y);for(int p=0;p<N;p++)if(s.iq[p]<0)sites.push_back(p);if(labels.size()!=sites.size())abort();do{for(int k=0;k<(int)labels.size();k++)s.q[labels[k]]=sites[k];vector<int> sig(s.q,s.q+N);if(emitted.insert(sig).second){hits++;legalwords.insert({w[0],w[1],w[2],w[3]});cout<<"{\"w\":[";for(int k=0;k<4;k++)cout<<(k?",":"")<<w[k];cout<<"],\"q\":[";for(int y=0;y<N;y++)cout<<(y?",":"")<<s.q[y];cout<<"],\"unseen\":"<<labels.size()<<",\"text\":[";for(int b=0;b<B;b++){cout<<(b?",":"")<<"[";for(int t=0;t<s.t[b];t++)cout<<(t?",":"")<<(int)s.text[b][t];cout<<"]";}cout<<"]";if(budget||orth){cout<<",\"errors\":[";for(int b=0;b<B;b++)cout<<(b?",":"")<<s.errors[b];cout<<"],\"corrections\":[";bool first=true;for(int b=0;b<B;b++)for(int t=0;t<(int)crib[b].size();t++)if(crib[b][t]!=s.text[b][t]){cout<<(first?"":",")<<"["<<b<<","<<t<<","<<crib[b][t]<<","<<(int)s.text[b][t]<<","<<cost(crib[b][t],s.text[b][t])<<"]";first=false;}cout<<"]";}cout<<"}\n";if(hits>=(uint64_t)limit){limited=true;return;}}}while(mode==1&&next_permutation(sites.begin(),sites.end()));}
// Original exact lazy naming on latent suffixes, after every crib constraint.
void suffix(State s){if(stopped||limited)return;nodes++;if((nodes&1023)==0&&timeout())return;bool change=true;while(change){change=false;for(int b=0;b<B;b++)while(s.t[b]<(int)ct[b].size()){int y=ct[b][s.t[b]],p=s.q[y];if(p<0)break;int pos=0;while(pos<N&&s.d[b][pos]!=p)pos++;if(pos==N||rl[pos]<0)return;advance(s,b,rl[pos]);change=true;}}bool done=true;for(int b=0;b<B;b++)if(s.t[b]<(int)ct[b].size())done=false;if(done){emit(s);return;}bool seen[NN]={};int besty=-1,bestcount=N+1,bestocc=0;vector<int>best;for(int b=0;b<B;b++)if(s.t[b]<(int)ct[b].size()){int y=ct[b][s.t[b]];if(seen[y])continue;seen[y]=true;bool allow[NN];fill(allow,allow+N,true);int occ=0;for(int c=0;c<B;c++)if(s.t[c]<(int)ct[c].size()&&ct[c][s.t[c]]==y){occ++;bool here[NN]={};for(int a=0;a<A;a++){int p=s.d[c][rs[a]];if(s.iq[p]<0)here[p]=true;}for(int p=0;p<N;p++)allow[p]&=here[p];}vector<int>sites;for(int p=0;p<N;p++)if(allow[p])sites.push_back(p);if(sites.empty())return;if((int)sites.size()<bestcount||((int)sites.size()==bestcount&&occ>bestocc)){besty=y;bestcount=sites.size();bestocc=occ;best=sites;}}for(int p:best){State c=s;if(cardbind(c,besty,p)){branches++;suffix(c);}if(stopped||limited)return;}}
// Exact-zero-cost assumptions first. A relaxed coordinate can use every letter,
// still subject to the original actual per-path paid-error counter.
void prefix(State s,int b){if(stopped||limited)return;while(b<B){while(s.t[b]<(int)crib[b].size()){presteps++;if((presteps&1023)==0&&timeout())return;int t=s.t[b],g=gid[b][t],y=ct[b][t];if(!relaxed[g])trace.set(g);vector<int>opts;if(relaxed[g]){for(int a=0;a<A;a++)opts.push_back(a);}else opts=choices1020(crib[b][t]);vector<int>valid;for(int a:opts){int delta=(fault==2&&rep[g]!=b)?0:cost(crib[b][t],a);int p=s.d[b][rs[a]];if(s.errors[b]+delta<=budget&&(s.q[y]<0?s.iq[p]<0:s.q[y]==p))valid.push_back(a);}if(valid.empty()){prefixreject++;return;}if(valid.size()==1){int a=valid[0];cardbind(s,y,s.d[b][rs[a]]);advance(s,b,a);continue;}for(int a:valid){State c=s;cardbind(c,y,c.d[b][rs[a]]);advance(c,b,a);prefix(c,b);if(stopped||limited)return;}return;}b++;}namingentries++;suffix(s);}
// Relative two-output equations cancel the unknown initial deck. Reachable sites
// union over ALL free class choices, including the start letter's own action.
void make_intervals(){intervals.clear();for(int b=0;b<B;b++){int n=crib[b].size();for(int t=1;t<n;t++){bitset<NN>S;for(int a:choices1020(crib[b][t]))S.set(rs[a]);for(int s=t-1;s>=0;s--){bool possible=false;for(int a:choices1020(crib[b][s])){for(int p=0;p<N;p++)if(S[p]&&((rs[a]==P[a][p])==(ct[b][s]==ct[b][t]))){possible=true;break;}if(possible)break;}if(!possible){Interval in{b,s,t,{}};for(int u=s;u<=t;u++)in.support.set(gid[b][u]);intervals.push_back(in);intervalconflicts++;}bitset<NN>next;for(int a:choices1020(crib[b][s]))for(int p=0;p<N;p++)if(S[p])next.set(P[a][p]);S=next;}}}sort(intervals.begin(),intervals.end(),[](const Interval&a,const Interval&b){return array<int,4>{a.t-a.s,a.b,a.t,a.s}<array<int,4>{b.t-b.s,b.b,b.t,b.s};});}
int bound(const Mask&E,int counts[BB],int lbs[BB],Mask&chosen){boundchecks++;fill(counts,counts+BB,0);fill(lbs,lbs+BB,0);for(int g=0;g<ng;g++)if(E[g])for(int b=0;b<B;b++)if(gb[g]&(1<<b))counts[b]++;vector<Interval>available;for(auto&in:intervals)if((in.support&E).none()){if(chosen.none())chosen=in.support;available.push_back(in);}sort(available.begin(),available.end(),[](const Interval&a,const Interval&b){return array<int,3>{a.b,a.t,a.s}<array<int,3>{b.b,b.t,b.s};});int end[BB];fill(end,end+BB,-1);for(auto&in:available)if(in.s>end[in.b]){lbs[in.b]++;end[in.b]=in.t;}if(fault==1)for(int b=0;b<B;b++)if(lbs[b])lbs[b]++;int mx=0;for(int b=0;b<B;b++)mx=max(mx,counts[b]+lbs[b]);return mx;}

// Exact per-reset-path simultaneous two-output constraint checker. q/iq are
// temporary equality labels for relative sites, discarded after the crib;
// no latent suffix or full naming completion is explored by this bound.
struct JState {int16_t q[NN],iq[NN];uint8_t d[NN];};
struct JCore {Mask assumptions;uint32_t rows;uint8_t values[30][NN];};
vector<JCore> jcache[BB+1];
uint64_t jchecks=0,jprunes=0,jroots=0,jstates=0,jreuses=0,jstored=0,jrowbits=0,jassumbits=0;
double jseconds=0,jforest_deadline=0;uint64_t junknown=0;bool jgaveup=false;Mask jtrace;uint32_t jrows=0;
bool jdfs(JState s,int b,int t,int err,const Mask&E){
 jstates++;if((jstates&1023)==0&&timeout())return true; // timeout never proves infeasibility
 if(t==(int)crib[b].size())return true;
 int g=gid[b][t],y=ct[b][t];if(!E[g])jtrace.set(g);
 for(int a=0;a<A;a++){
  if(!E[g]&&cost(crib[b][t],a))continue;
  int delta=(fault==2&&rep[g]!=b)?0:cost(crib[b][t],a);
  if(err+delta>budget-(fault==6?1:0))continue;
  int p=s.d[rs[a]];if(s.q[y]>=0?s.q[y]!=p:s.iq[p]>=0)continue;
  JState c=s;c.q[y]=p;c.iq[p]=y;
  if(t+1<(int)crib[b].size()){
   jrows|=uint32_t(1)<<a;for(int u=0;u<N;u++)c.d[u]=s.d[P[a][u]];
  }
  if(jdfs(c,b,t+1,err+delta,E))return true;
 }
 return false;
}

// A second exact query joins the path sequences through one partial injection.
// Each path resets its deck and error counter, including all shared positions.
// It stops at the crib frontier and never expands a latent naming subtree.
bool jforest(JState s,int b,int t,int err,const Mask&E){
 jstates++;if((jstates&1023)==0){if(timeout())return true;if(seconds()>=jforest_deadline){jgaveup=true;return true;}}
 if(t==(int)crib[b].size()){
  if(++b==B)return true;
  reset1020(s.d,b);return jforest(s,b,0,0,E);
 }
 int g=gid[b][t],y=ct[b][t];if(!E[g])jtrace.set(g);
 for(int a=0;a<A;a++){
  if(!E[g]&&cost(crib[b][t],a))continue;
  int delta=(fault==2&&rep[g]!=b)?0:cost(crib[b][t],a);
  if(err+delta>budget-(fault==6?1:0))continue;
  int p=s.d[rs[a]];if(s.q[y]>=0?s.q[y]!=p:s.iq[p]>=0)continue;
  JState c=s;c.q[y]=p;c.iq[p]=y;
  if(t+1<(int)crib[b].size()){
   jrows|=uint32_t(1)<<a;for(int u=0;u<N;u++)c.d[u]=s.d[P[a][u]];
  }
  if(jforest(c,b,t+1,err+delta,E))return true;
 }
 return false;
}
bool jmatch(const JCore&c,const Mask&E){
 if((c.assumptions&E).any())return false;
 if(fault==5)return true; // injected wrong cross-keyword scope, controls only
 for(int a=0;a<A;a++)if((c.rows>>a)&1)if(memcmp(c.values[a],P[a],N))return false;
 return true;
}
// Return false only with a complete refutation. Separate paths each get budget;
// inherited opening positions are present in every descendant reset path.
bool joint(const Mask&E,Mask&explanation){
 double t0=seconds();jchecks++;
 for(int b=0;b<=B;b++){
  for(const auto&c:jcache[b])if(jmatch(c,E)){
   explanation=c.assumptions;jreuses++;jprunes++;jseconds+=seconds()-t0;return false;
  }
  JState s;fill(s.q,s.q+N,-1);fill(s.iq,s.iq+N,-1);reset1020(s.d,b==B?0:b);
  bool fixedok=true;for(int y=0;y<N;y++)if(fixedq[y]>=0){int p=fixedq[y];if(s.iq[p]>=0)fixedok=false;s.q[y]=p;s.iq[p]=y;}
  jtrace.reset();jrows=0;
  jgaveup=false;jforest_deadline=seconds()+8.0;bool sat=fixedok&&(b==B?jforest(s,0,0,0,E):jdfs(s,b,0,0,E));
  if(stopped){jseconds+=seconds()-t0;return true;}if(jgaveup)junknown++;
  if(!sat){
   JCore c{};c.assumptions=jtrace;c.rows=jrows;
   for(int a=0;a<A;a++)if((jrows>>a)&1)copy(P[a],P[a]+N,c.values[a]);
   // Bound cache storage; evicting cores only loses speed, never answers.
   if(jcache[b].size()<4096){jcache[b].push_back(c);jstored++;jrowbits+=__builtin_popcount(jrows);jassumbits+=jtrace.count();}
   explanation=jtrace;jprunes++;jseconds+=seconds()-t0;return false;
  }
 }
 jseconds+=seconds()-t0;return true;
}
void repair(Mask E){if(stopped||limited||!visited.insert(E).second)return;masks++;if((masks&255)==0&&timeout())return;int counts[BB],lbs[BB];Mask core;int lb=bound(E,counts,lbs,core);if(lb>budget){boundprunes++;return;}if(core.none()&&!joint(E,core)){/* branch on proved zero-cost assumptions */}
 else if(core.none()){State s{};fill(s.q,s.q+N,-1);fill(s.iq,s.iq+N,-1);for(int y=0;y<N;y++)if(fixedq[y]>=0&&!cardbind(s,y,fixedq[y]))return;for(int b=0;b<B;b++)reset1020(s.d[b],b);relaxed=E;trace.reset();oracles++;prefix(s,0);core=trace; // union of the exact oracle's actually consulted zero-cost assumptions
 // Once its witnesses are blocked, the exhaustive trace is an explanation for
 // absence of any further witness under those consulted assumptions.
 }
 if(stopped||limited)return;core&=~E;cores++;corebits+=core.count();for(int g=0;g<ng;g++)if(core[g]){bool ok=true;for(int b=0;b<B;b++)if((gb[g]&(1<<b))&&counts[b]>=budget)ok=false;if(ok){Mask child=E;child.set(g);repair(child);}if(stopped||limited)return;}}
void keyword(int k){if(stopped||limited)return;if(k<4){for(int v:dom[k]){w[k]=v;keyword(k+1);if(stopped||limited)return;}return;}int idx=((w[0]*base+w[1])*base+w[2])*base+w[3];if(fault==4&&idx==skip)return;if(timeout())return;words++;for(int a=0;a<A;a++)for(int p=0;p<N;p++)P[a][p]=actions[((w[0]*base+w[1])*A+a)*N+p];double t0=seconds();auto m0=masks,b0=boundprunes,o0=oracles,n0=nodes,h0=hits,jc0=jchecks,jp0=jprunes,jr0=jreuses,js0=jstates;double jt0=jseconds;make_intervals();int counts[BB],lbs[BB];Mask chosen;int rootlb=bound({},counts,lbs,chosen);bool rp=rootlb>budget;if(!rp){Mask all;for(int g=0;g<ng;g++)all.set(g);Mask ex;if(!joint(all,ex)){rp=true;jroots++;}}if(rp){rootprunes++;boundprunes++;}else{visited.clear();emitted.clear();repair({});}cout<<"{\"keyword_stats\":true,\"w\":[";for(int j=0;j<4;j++)cout<<(j?",":"")<<w[j];cout<<"],\"seconds\":"<<seconds()-t0<<",\"intervals\":"<<intervals.size()<<",\"root_lb\":"<<rootlb<<",\"path_lb\":[";for(int b=0;b<B;b++)cout<<(b?",":"")<<lbs[b];cout<<"],\"root_pruned\":"<<(rp?"true":"false")<<",\"masks\":"<<masks-m0<<",\"bound_pruned\":"<<boundprunes-b0<<",\"oracles\":"<<oracles-o0<<",\"nodes\":"<<nodes-n0<<",\"hits\":"<<hits-h0<<",\"joint_checks\":"<<jchecks-jc0<<",\"joint_pruned\":"<<jprunes-jp0<<",\"joint_reuses\":"<<jreuses-jr0<<",\"joint_states\":"<<jstates-js0<<",\"joint_seconds\":"<<jseconds-jt0<<",\"exhaustive\":"<<(!stopped&&!limited?"true":"false")<<"}\n";}
int main(int argc,char**argv){if(argc!=4)return 4;role1020=stoi(argv[2]);{ifstream mf(argv[3]);for(int b=0;b<BB;b++)mf>>c01020[b];if(!mf)return 7;}ifstream f(argv[1],ios::binary);actions=vector<uint8_t>(istreambuf_iterator<char>(f),{});cin>>N>>A>>B>>base>>cap>>limit>>mode>>fault>>skip>>budget>>orth;if(N>NN||B>BB||A>30||A<1||actions.size()!=(size_t)A*A*A*N)return 2;fill(rl,rl+N,-1);for(int a=0;a<A;a++)any1020.push_back(a);for(int a=0;a<A;a++){rs[a]=A<=27?3*a:N*a/A;if(rs[a]>=N)return 2;rl[rs[a]]=a;}for(int a=0;a<A;a++)for(int c=0;c<A;c++)if(cls(a)==cls(c))freeletters[a].push_back(c);for(int k=0;k<4;k++){int n;cin>>n;while(n--){int x;cin>>x;dom[k].push_back(x);}}for(int y=0;y<N;y++)cin>>fixedq[y];for(int b=0;b<B;b++){int n,c;cin>>n>>c;if(n>LL||c>n)return 3;while(n--){int x;cin>>x;ct[b].push_back(x);}while(c--){int x;cin>>x;crib[b].push_back(x);}}
 // Equal reset-prefix paths with equal expected free classes have one physical
 // paid-error variable, inherited by EACH participating body path.
 for(int b=0;b<B;b++)for(int t=0;t<(int)crib[b].size();t++){int g=-1;for(int c=0;c<b;c++)if(t<(int)crib[c].size()&&cls(crib[b][t])==cls(crib[c][t])&&equal(ct[b].begin(),ct[b].begin()+t+1,ct[c].begin())){g=gid[c][t];break;}if(g<0){g=ng++;if(ng>CC)return 6;rep[g]=b;}gid[b][t]=g;gb[g]|=1<<b;}if(fault==2)for(int g=0;g<ng;g++)gb[g]=1<<rep[g];
 started=chrono::steady_clock::now();keyword(0);cout<<"{\"summary\":true,\"words\":"<<words<<",\"nodes\":"<<nodes<<",\"branches\":"<<branches<<",\"prefix_rejected\":"<<prefixreject<<",\"hits\":"<<hits<<",\"legal_keywords\":"<<legalwords.size()<<",\"exhaustive\":"<<(!stopped&&!limited?"true":"false")<<",\"status\":\""<<(stopped?"UNKNOWN":limited?"WITNESS_LIMIT":hits?"EXHAUSTIVE":"EMPTY")<<"\",\"seconds\":"<<seconds()<<",\"last_keyword\":[";for(int k=0;k<4;k++)cout<<(k?",":"")<<w[k];cout<<"],\"groups\":"<<ng<<",\"root_pruned\":"<<rootprunes<<",\"bound_checks\":"<<boundchecks<<",\"bound_pruned\":"<<boundprunes<<",\"masks\":"<<masks<<",\"oracles\":"<<oracles<<",\"prefix_steps\":"<<presteps<<",\"interval_conflicts\":"<<intervalconflicts<<",\"cores\":"<<cores<<",\"core_bits\":"<<corebits<<",\"joint_forest_unknown\":"<<junknown<<",\"joint_checks\":"<<jchecks<<",\"joint_pruned\":"<<jprunes<<",\"joint_root_beyond_interval\":"<<jroots<<",\"joint_reuses\":"<<jreuses<<",\"joint_cores\":"<<jstored<<",\"joint_row_bits\":"<<jrowbits<<",\"joint_assumption_bits\":"<<jassumbits<<",\"joint_states\":"<<jstates<<",\"joint_seconds\":"<<jseconds<<",\"naming_entries\":"<<namingentries<<"}\n";}
