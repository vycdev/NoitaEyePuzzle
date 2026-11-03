// Exact CL puzzle naming search, copied from981 with sound look-ahead.
// No language model or source passages. All relaxed masks over-approximate paths.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <set>
#include <string>
#include <unordered_set>
#include <vector>
using namespace std;
constexpr int NN=83,BB=9,LL=150;
using Mask=__uint128_t;
struct State {int16_t q[NN],iq[NN]; uint8_t d[BB][NN],text[BB][LL];int t[BB];};
int N,A,B,base,mode,fault,limit,skip,flags=31,horizon=12,probe_budget=128,retain=0;double cap;
vector<int> dom[4],ct[BB],crib[BB];int fixedq[NN],w[4],truthq[NN];
uint8_t pull[27][27][NN],moveby[27][NN];
Mask backmask[BB][LL+1][NN],full;bool backready=false;
uint64_t nodes=0,words=0,hits=0,branches=0,prefixreject=0,fcuts=0,dcuts=0,hcuts=0,pcuts=0,cachehits=0,probenodes=0,retention[5]={};
bool stopped=false,limited=false;
chrono::steady_clock::time_point started;set<array<int,4>> legalwords;
unordered_set<string> nogoods;
double seconds(){return chrono::duration<double>(chrono::steady_clock::now()-started).count();}
bool timeout(){if(seconds()>=cap){stopped=true;return true;}return false;}
int pop(Mask m){return __builtin_popcountll((uint64_t)m)+__builtin_popcountll((uint64_t)(m>>64));}
int take(Mask &m){uint64_t lo=m;int p=lo?__builtin_ctzll(lo):64+__builtin_ctzll((uint64_t)(m>>64));m&=m-1;return p;}
bool bind(State &s,int y,int p){
 if(s.q[y]>=0)return s.q[y]==p;
 if(fault!=1&&s.iq[p]>=0)return false;
 s.q[y]=p;s.iq[p]=y;return true;
}
void advance(State &s,int b,int a){
 s.text[b][s.t[b]++]=a;uint8_t next[NN];auto P=pull[a][w[a%4]];
 for(int p=0;p<N;p++)next[p]=s.d[b][P[p]];
 copy(next,next+N,s.d[b]);
}
void emit(State s){
 vector<int> labels,sites;for(int y=0;y<N;y++)if(s.q[y]<0)labels.push_back(y);
 for(int p=0;p<N;p++)if(s.iq[p]<0)sites.push_back(p);
 if(labels.size()!=sites.size()&&fault!=1)abort();
 do{
  for(int i=0;i<(int)labels.size();i++)s.q[labels[i]]=sites[i];
  hits++;legalwords.insert({w[0],w[1],w[2],w[3]});
  cout<<"{\"w\":[";for(int k=0;k<4;k++)cout<<(k?",":"")<<w[k];cout<<"],\"q\":[";
  for(int y=0;y<N;y++)cout<<(y?",":"")<<s.q[y];cout<<"],\"unseen\":"<<labels.size()<<",\"text\":[";
  for(int b=0;b<B;b++){cout<<(b?",":"")<<"[";for(int t=0;t<s.t[b];t++)cout<<(t?",":"")<<(int)s.text[b][t];cout<<"]";}cout<<"]}\n";
  if(hits>=(uint64_t)limit){limited=true;return;}
 }while(mode==1&&next_permutation(sites.begin(),sites.end()));
}
void buildback(){
 if(backready)return;backready=true;
 for(int a=0;a<A;a++)for(int p=0;p<N;p++)moveby[a][pull[a][w[a%4]][p]]=p;
 for(int b=0;b<B;b++){
  int len=ct[b].size();for(int y=0;y<N;y++)backmask[b][len][y]=full;
  for(int t=len-1;t>=0;t--)for(int y=0;y<N;y++){
   Mask next=backmask[b][t+1][y],m=0;
   for(int p=0;p<N;p++){
    if(ct[b][t]==y){
     if(p%3==0&&p<3*A){int a=p/3;if((t>=(int)crib[b].size()||crib[b][t]==a)&&(next>>moveby[a][p]&1))m|=Mask(1)<<p;}
    }else if(next==full&&t>=(int)crib[b].size())m|=Mask(1)<<p;
    else for(int a=0;a<A;a++)if((t>=(int)crib[b].size()||crib[b][t]==a)&&p!=3*a&&(next>>moveby[a][p]&1)){m|=Mask(1)<<p;break;}
   }
   backmask[b][t][y]=m;
  }
 }
}
bool truthcompatible(const State &s){if(!retain)return false;for(int y=0;y<N;y++)if(s.q[y]>=0&&s.q[y]!=truthq[y])return false;return true;}
void checkret(bool ok,bool tc,int rule){if(tc){retention[rule]++;if(!ok){cerr<<"TRUTH_LOST rule "<<rule<<"\n";exit(8);}}}
// A cache key stores exact bytes, not a hash alone. Hash collisions compare bytes.
string bodykey(const State&s,int b,int end){
 string k;k.push_back(char(b));k.push_back(char(s.t[b]));k.push_back(char(end));
 k.append((const char*)s.d[b],N);
 for(int y=0;y<N;y++)k.push_back(char(s.q[y]+1));return k;
}
// Exact local continuation with a node allowance. TRUE means feasible OR unknown.
// Only a completely explored empty continuation can prune or enter the cache.
bool probe(State s,int b,int end,int &left){
 if(s.t[b]>=end)return true;
 if(--left<0)return true;
 probenodes++;if(flags&16)checkret(true,truthcompatible(s),4);
 string key;if(flags&16){key=bodykey(s,b,end);if(nogoods.count(key)){cachehits++;checkret(false,truthcompatible(s),4);return false;}}
 int y=ct[b][s.t[b]];bool possible=false;
 for(int a=0;a<A;a++){
  if(s.t[b]<(int)crib[b].size()&&crib[b][s.t[b]]!=a)continue;
  int p=s.d[b][3*a];
  if(s.q[y]>=0?s.q[y]!=p:s.iq[p]>=0)continue;
  State ch=s;if(!bind(ch,y,p))continue;advance(ch,b,a);
  if(probe(ch,b,end,left)){possible=true;break;}
 }
 if(!possible&&(flags&16)&&nogoods.size()<100000)nogoods.insert(std::move(key));
 return possible;
}
bool augment(int y,Mask *D,int *match,bool *seen){
 Mask m=D[y];while(m){int p=take(m);if(seen[p])continue;seen[p]=true;if(match[p]<0||augment(match[p],D,match,seen)){match[p]=y;return true;}}return false;
}
bool matching(Mask*D){int match[NN];fill(match,match+N,-1);vector<int> ys;for(int y=0;y<N;y++)ys.push_back(y);
 sort(ys.begin(),ys.end(),[&](int x,int y){return pop(D[x])<pop(D[y]);});
 for(int y:ys){bool seen[NN]={};if(!augment(y,D,match,seen))return false;}return true;
}
void dfs(State s){
 if(stopped||limited)return;
 nodes++;if((nodes&255)==0&&timeout())return;
 bool change=true;
 while(change){change=false;
  for(int b=0;b<B;b++)while(s.t[b]<(int)ct[b].size()){
   int y=ct[b][s.t[b]],p=s.q[y];if(p<0)break;
   int pos=0;while(pos<N&&s.d[b][pos]!=p)pos++;
   if(pos>=3*A||pos%3)return;int a=pos/3;
   if(s.t[b]<(int)crib[b].size()&&crib[b][s.t[b]]!=a)return;
   advance(s,b,a);change=true;
  }
 }
 bool tc=truthcompatible(s);
 bool done=true;for(int b=0;b<B;b++)if(s.t[b]<(int)ct[b].size())done=false;
 if(done){emit(s);return;}
 Mask D[NN],unused=0;for(int p=0;p<N;p++)if(s.iq[p]<0)unused|=Mask(1)<<p;
 for(int y=0;y<N;y++)D[y]=s.q[y]<0?unused:Mask(1)<<s.q[y];
 int occ[NN]={};bool frontier[NN]={};
 for(int b=0;b<B;b++)if(s.t[b]<(int)ct[b].size()){
  int y=ct[b][s.t[b]];frontier[y]=true;occ[y]++;
  Mask m=0;for(int a=0;a<A;a++)if(s.t[b]>=(int)crib[b].size()||crib[b][s.t[b]]==a)m|=Mask(1)<<s.d[b][3*a];D[y]&=m;
 }
 // Shared ciphertext reset prefixes imply equal plaintext paths. The baseline
 // already intersects simultaneous labels. With c enabled also check alignment
 // and domains at each still-identical prefix position (no guessed equality).
 if(flags&4){
  bool ok=true;
  for(int b=0;b<B;b++)for(int c=0;c<b;c++)if(s.t[b]==s.t[c]){
   int t=s.t[b];bool same=true;for(int i=0;i<t;i++)if(ct[b][i]!=ct[c][i]){same=false;break;}
   if(same)for(int p=0;p<N;p++)if(s.d[b][p]!=s.d[c][p])ok=false;
  }
  checkret(ok,tc,2);if(!ok)return;
 }
 if(flags&3){
  buildback();bool ok=true;
  for(int b=0;b<B;b++){
   int t=s.t[b];if(t==(int)ct[b].size())continue;
   for(int y=0;y<N;y++){
    Mask m=backmask[b][t][y];if(m==full)continue;
    if(s.q[y]>=0){if(flags&1){bool found=false;while(m)if(s.d[b][take(m)]==s.q[y]){found=true;break;}if(!found){ok=false;break;}}}
    else if(flags&2){Mask sites=0;while(m)sites|=Mask(1)<<s.d[b][take(m)];D[y]&=sites;}
   }
   if(!ok)break;
  }
  checkret(ok,tc,0);if(!ok){fcuts++;return;}
 }
 bool ok=true;for(int y=0;y<N;y++)if(!D[y]){ok=false;break;}
 if(tc)for(int y=0;y<N;y++)if(!(D[y]>>truthq[y]&1)){cerr<<"TRUTH_DOMAIN_LOST "<<y<<"\n";exit(8);}
 checkret(ok,tc,1);if(!ok){dcuts++;return;}
 if(flags&2){ok=matching(D);checkret(ok,tc,1);if(!ok){hcuts++;return;}}
 // a: bounded exact reachability through full deck states, in addition to the
 // unbounded one-card overapproximation. Every rejected path is proved empty.
 if((flags&1)&&horizon>0){
  vector<int> bs;for(int b=0;b<B;b++)if(s.t[b]<(int)ct[b].size())bs.push_back(b);
  if(flags&8)sort(bs.begin(),bs.end(),[&](int b,int c){int y=ct[b][s.t[b]],z=ct[c][s.t[c]];return pop(D[y])<pop(D[z]);});
  for(int b:bs){int left=probe_budget;ok=probe(s,b,min((int)ct[b].size(),s.t[b]+horizon),left);checkret(ok,tc,0);if(!ok){pcuts++;return;}}
 }
 int besty=-1,bestcount=N+1,bestocc=0;
 vector<int> order;bool was[NN]={};for(int b=0;b<B;b++)if(s.t[b]<(int)ct[b].size()){int y=ct[b][s.t[b]];if(!was[y]){was[y]=true;order.push_back(y);}}
 for(int y=0;y<N;y++)if(!was[y])order.push_back(y);
 if(flags&8)for(int b=0;b<B;b++)for(int t=s.t[b]+1;t<(int)ct[b].size();t++)occ[ct[b][t]]++;
 for(int y:order)if(s.q[y]<0&&(frontier[y]||((flags&2)&&(flags&8)&&D[y]!=unused))){
  int n=pop(D[y]);if(n<bestcount||(n==bestcount&&occ[y]>bestocc)){besty=y;bestcount=n;bestocc=occ[y];}
 }
 if(besty<0)abort();
 checkret(true,tc,3);Mask sites=D[besty];
 while(sites){int p=take(sites);State child=s;if(bind(child,besty,p)){branches++;dfs(child);}if(stopped||limited)return;}
}
void keyword(int k){
 if(stopped||limited)return;
 if(k<4){for(int v:dom[k]){w[k]=v;keyword(k+1);if(stopped||limited)return;}return;}
 int index=((w[0]*base+w[1])*base+w[2])*base+w[3];if(fault==2&&index==skip)return;
 if((words&255)==0&&timeout())return;words++;
 State s{};fill(s.q,s.q+N,-1);fill(s.iq,s.iq+N,-1);
 for(int y=0;y<N;y++)if(fixedq[y]>=0&&!bind(s,y,fixedq[y]))return;
 for(int b=0;b<B;b++)iota(s.d[b],s.d[b]+N,0);
 for(int b=0;b<B;b++)for(int a:crib[b]){
  int y=ct[b][s.t[b]],p=s.d[b][3*a];if(!bind(s,y,p)){prefixreject++;return;}advance(s,b,a);
 }
 backready=false;nogoods.clear();dfs(s);
}
int main(){
 cin>>N>>A>>B>>base>>cap>>limit>>mode>>fault>>skip>>flags>>horizon>>probe_budget>>retain;
 if(N>NN||B>BB||3*A>N||A>27)return 2;
 for(int k=0;k<4;k++){int n;cin>>n;while(n--){int x;cin>>x;dom[k].push_back(x);}}
 for(int y=0;y<N;y++)cin>>fixedq[y];
 if(retain)for(int y=0;y<N;y++)cin>>truthq[y];
 for(int b=0;b<B;b++){int n,c;cin>>n>>c;if(n>LL||c>n)return 3;while(n--){int x;cin>>x;ct[b].push_back(x);}while(c--){int x;cin>>x;crib[b].push_back(x);}}
 for(int a=0;a<A;a++)for(int v=0;v<base;v++){
  vector<int>T(N);iota(T.begin(),T.end(),0);vector<int> bank,other;
  for(int p=0;p<N;p++)if(p<3*A&&p%3==0)bank.push_back(p);else other.push_back(p);
  for(auto group:{bank,other}){int n=group.size();vector<int>route(n);iota(route.begin(),route.end(),0);
   sort(route.begin(),route.end(),[&](int r,int t){return pair<int,int>{(r+a+3*v)%5,(r+2*v+a/3)%n}<pair<int,int>{(t+a+3*v)%5,(t+2*v+a/3)%n};});
   for(int i=0;i<n;i++)T[group[route[i]]]=group[route[(i+1+a%3)%n]];
  }
  for(int p=0;p<N;p++)pull[a][v][p]=T[(p+1)%N];
 }
 full=(Mask(1)<<N)-1;started=chrono::steady_clock::now();keyword(0);
 cout<<"{\"summary\":true,\"words\":"<<words<<",\"nodes\":"<<nodes<<",\"branches\":"<<branches<<",\"prefix_rejected\":"<<prefixreject<<",\"hits\":"<<hits<<",\"legal_keywords\":"<<legalwords.size()<<",\"exhaustive\":"<<(!stopped&&!limited?"true":"false")<<",\"status\":\""<<(stopped?"UNKNOWN":limited?"WITNESS_LIMIT":hits?"EXHAUSTIVE":"EMPTY")<<"\",\"seconds\":"<<seconds()<<",\"forward_cuts\":"<<fcuts<<",\"domain_cuts\":"<<dcuts<<",\"matching_cuts\":"<<hcuts<<",\"probe_cuts\":"<<pcuts<<",\"probe_nodes\":"<<probenodes<<",\"cache_hits\":"<<cachehits<<",\"retention\":[";
 for(int i=0;i<5;i++)cout<<(i?",":"")<<retention[i];cout<<"]}\n";
}
