// Step1016 development-only relation-level A4 form consumer. Exact puzzle search.
// Forks and transported readers are constraints; -1 means an unspecified letter.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <fstream>
#include <numeric>
#include <set>
#include <vector>
using namespace std;
constexpr int NN=83,BB=9,LL=150;
struct State {int16_t q[NN],iq[NN]; uint8_t d[BB][NN],text[BB][LL];int t[BB];};
int N,A,B,base,mode,fault,limit,skip,relation_t;double cap;
int fork_at[BB][BB];uint64_t relation_checks=0,relation_rejects=0;
vector<uint8_t> supplied_actions;
int readsite[30],readletter[NN];
vector<int> dom[4],ct[BB],crib[BB];int fixedq[NN],w[4];
uint8_t pull[30][30][NN];
uint64_t nodes=0,words=0,hits=0,branches=0,prefixreject=0;bool stopped=false,limited=false;
chrono::steady_clock::time_point started;set<array<int,4>> legalwords;
double seconds(){return chrono::duration<double>(chrono::steady_clock::now()-started).count();}
bool timeout(){if(seconds()>=cap){stopped=true;return true;}return false;}
bool bind(State &s,int y,int p){
 if(s.q[y]>=0)return s.q[y]==p;
 if(s.iq[p]>=0)return false;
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
 if(labels.size()!=sites.size())abort();
 do{
  for(int i=0;i<(int)labels.size();i++)s.q[labels[i]]=sites[i];
  hits++;legalwords.insert({w[0],w[1],w[2],w[3]});
  cout<<"{\"w\":[";for(int k=0;k<4;k++)cout<<(k?",":"")<<w[k];cout<<"],\"q\":[";
  for(int y=0;y<N;y++)cout<<(y?",":"")<<s.q[y];cout<<"],\"unseen\":"<<labels.size()<<",\"text\":[";
  for(int b=0;b<B;b++){cout<<(b?",":"")<<"[";for(int t=0;t<s.t[b];t++)cout<<(t?",":"")<<(int)s.text[b][t];cout<<"]";}cout<<"]}\n";
  if(hits>=(uint64_t)limit){limited=true;return;}
 }while(mode==1&&next_permutation(sites.begin(),sites.end()));
}
// d_b = F_b^{-1}; equality of d_x r(x) and d_y r(y) is exactly
// r(y)=F_y F_x^{-1}r(x), without assigning the unknown initial naming.
bool relations(const State&s){
 for(int b=0;b<B;b++)for(int c=b+1;c<B;c++){
  int f=fork_at[b][c];
  for(int t=0;t<min(f,min(s.t[b],s.t[c]));t++)if(s.text[b][t]!=s.text[c][t])return false;
  if(f<(int)ct[b].size()&&f<(int)ct[c].size()&&s.t[b]>f&&s.t[c]>f&&s.text[b][f]==s.text[c][f])return false;
 }
 int t=relation_t;if(t<0||B<2||s.t[0]<=t||s.t[1]<=t)return true;
 relation_checks++;int d[2][NN];for(int b=0;b<2;b++){
  iota(d[b],d[b]+N,0);
  for(int u=0;u<t;u++){
   int a=s.text[b][u];auto P=pull[a][w[a%4]];int next[NN];
   for(int p=0;p<N;p++)next[p]=fault==3?P[d[b][p]]:d[b][P[p]];
   copy(next,next+N,d[b]);
  }
 }
 bool equal_sites=d[0][readsite[s.text[0][t]]]==d[1][readsite[s.text[1][t]]];
 if(fault==2)equal_sites=s.text[0][t]==s.text[1][t];
 bool ok=equal_sites==(ct[0][t]==ct[1][t]);if(!ok)relation_rejects++;return ok;
}
// Sound necessary-condition probes. Abandoning a probe returns MAYBE, never NO.
#ifndef PRUNE_R
#define PRUNE_R 0
#endif
#ifndef PRUNE_J
#define PRUNE_J 0
#endif
uint64_t rchecks=0,rprunes=0,jchecks=0,jprunes=0,jstates=0,junknown=0,jreuses=0,jstored=0;
int upto(int b){return min((int)ct[b].size(),max((int)crib[b].size(),b<2?relation_t+1:0));}
// R: force literal readers in a temporary partial naming, decoding already bound
// free readers. This is unit propagation, not a guessed free letter. The original
// path state is untouched; any completion must extend every temporary binding.
bool reader_bound(const State&root){
 rchecks++;State s=root;bool changed=true;
 while(changed){changed=false;
  for(int b=0;b<B;b++)while(s.t[b]<upto(b)){
   int t=s.t[b],y=ct[b][t],a=t<(int)crib[b].size()?crib[b][t]:-1;
   if(a<0){if(s.q[y]<0)break;int p=0;while(p<N&&s.d[b][p]!=s.q[y])p++;if(p==N||readletter[p]<0){rprunes++;return false;}a=readletter[p];}
   if(!bind(s,y,int(s.d[b][readsite[a]]))){rprunes++;return false;}
   advance(s,b,a);if(!relations(s)){rprunes++;return false;}changed=true;
  }
 }
 // Frontier reader domains also enforce a fork or transported return as soon as
 // the opposite path is decoded there, before this card is bound in the DFS.
 for(int b=0;b<B;b++)if(s.t[b]<upto(b)){
  int t=s.t[b],y=ct[b][t];bool any=false;
  for(int a=0;a<A&&!any;a++){
   if(t<(int)crib[b].size()&&crib[b][t]>=0&&crib[b][t]!=a)continue;
   int p=s.d[b][readsite[a]];if(s.q[y]>=0?s.q[y]!=p:s.iq[p]>=0)continue;
   bool ok=true;
   for(int c=0;c<B&&ok;c++)if(c!=b&&s.t[c]>t){int f=fork_at[b][c];if(t<f&&a!=s.text[c][t])ok=false;if(t==f&&a==s.text[c][t])ok=false;}
   if(ok&&b<2&&t==relation_t&&s.t[1-b]>t){
    int d[NN];iota(d,d+N,0);for(int u=0;u<t;u++){int aa=s.text[1-b][u];auto P=pull[aa][w[aa%4]];int next[NN];for(int v=0;v<N;v++)next[v]=fault==3?P[d[v]]:d[P[v]];copy(next,next+N,d);}
    bool eq=p==d[readsite[s.text[1-b][t]]];if(fault==2)eq=a==s.text[1-b][t];ok=eq==(ct[b][t]==ct[1-b][t]);
   }
   any=ok;
  }
  if(!any){rprunes++;return false;}
 }
 return true;
}
#include <bitset>
// J is the 1008 exact joint free-class crib forest, conditioned on the current
// naming. All unspecified coordinates range over the full alphabet; errors=0.
// Its failure is a necessary refutation; success is only MAYBE for the suffix.
struct JCore {bitset<NN> used;int16_t values[NN];};
vector<JCore> jcache;const State*jroot;bitset<NN> jtrace;
int jsteps;bool jgaveup;
void consult(const State&s,int y,int p){
 if(jroot->q[y]>=0)jtrace.set(y);
 if(jroot->iq[p]>=0)jtrace.set(jroot->iq[p]);
}
bool forest(State s,int b){
 jstates++;if(++jsteps>4096){jgaveup=true;return true;}
 if(s.t[b]>=upto(b)){if(++b==B)return true;return forest(s,b);}
 int t=s.t[b],y=ct[b][t];
 for(int a=0;a<A;a++){
  if(t<(int)crib[b].size()&&crib[b][t]>=0&&crib[b][t]!=a)continue;
  int p=s.d[b][readsite[a]];consult(s,y,p);
  State c=s;if(!bind(c,y,p))continue;advance(c,b,a);
  if(PRUNE_R&&!relations(c))continue;
  if(forest(c,b))return true;
 }
 return false;
}
bool joint_bound(const State&root){
 jchecks++;
 for(const auto&c:jcache){bool match=true;for(int y=0;y<N&&match;y++)if(c.used[y]&&root.q[y]!=c.values[y])match=false;if(match){jreuses++;jprunes++;return false;}}
 // Reset decks to the current exact body frontiers; shared naming persists
 // across the forest. The scopes include process input and exact keyword;
 // keyword() clears the cache before installing each action table.
 jroot=&root;jtrace.reset();
 // The already-decoded paths depend on these root assignments too.
 for(int b=0;b<B;b++)for(int t=0;t<root.t[b];t++)jtrace.set(ct[b][t]);
 jsteps=0;jgaveup=false;
 bool maybe=forest(root,0);if(jgaveup)junknown++;
 if(!maybe){JCore c{};c.used=jtrace;for(int y=0;y<N;y++)c.values[y]=root.q[y];if(jcache.size()<256){jcache.push_back(c);jstored++;}jprunes++;return false;}
 return true;
}

void dfs(State s){
 if(stopped||limited)return;
 nodes++;if((nodes&1023)==0&&timeout())return;
 if(!relations(s))return;
 bool change=true;
 while(change){change=false;
  for(int b=0;b<B;b++)while(s.t[b]<(int)ct[b].size()){
   int y=ct[b][s.t[b]],p=s.q[y];if(p<0)break;
   int pos=0;while(pos<N&&s.d[b][pos]!=p)pos++;
   if(readletter[pos]<0)return;int a=readletter[pos];
   if(s.t[b]<(int)crib[b].size()&&crib[b][s.t[b]]>=0&&crib[b][s.t[b]]!=a)return;
   advance(s,b,a);if(!relations(s))return;change=true;
  }
 }
 if(fault==4)return; // injected unsound prune, finite controls only
 if(PRUNE_R&&!reader_bound(s))return;
 if(PRUNE_J&&!joint_bound(s))return;
 bool done=true;for(int b=0;b<B;b++)if(s.t[b]<(int)ct[b].size())done=false;
 if(done){emit(s);return;}
 // Intersect every simultaneous frontier for each new label; choose MRV.
 bool seen[NN]={};int besty=-1,bestcount=N+1,bestocc=0;vector<int> bestsites;
 for(int b=0;b<B;b++)if(s.t[b]<(int)ct[b].size()){
  int y=ct[b][s.t[b]];if(seen[y])continue;seen[y]=true;
  bool allowed[NN];fill(allowed,allowed+N,true);int occ=0;
  for(int c=0;c<B;c++)if(s.t[c]<(int)ct[c].size()&&ct[c][s.t[c]]==y){
   occ++;bool here[NN]={};
   for(int a=0;a<A;a++)if(s.t[c]>=(int)crib[c].size()||crib[c][s.t[c]]<0||crib[c][s.t[c]]==a){int p=s.d[c][readsite[a]];if(s.iq[p]<0)here[p]=true;}
   for(int p=0;p<N;p++)allowed[p]=allowed[p]&&here[p];
  }
  vector<int> sites;for(int p=0;p<N;p++)if(allowed[p])sites.push_back(p);
  if(sites.empty())return;
  if((int)sites.size()<bestcount||((int)sites.size()==bestcount&&occ>bestocc)){besty=y;bestcount=sites.size();bestocc=occ;bestsites=sites;}
 }
 for(int p:bestsites){State child=s;if(bind(child,besty,p)){branches++;dfs(child);}if(stopped||limited)return;}
}
void keyword(int k){
 if(stopped||limited)return;
 if(k<4){for(int v:dom[k]){w[k]=v;keyword(k+1);if(stopped||limited)return;}return;}
 int index=((w[0]*base+w[1])*base+w[2])*base+w[3];if(index==skip)return;
 if(timeout())return;words++;
 if(!supplied_actions.empty())for(int a=0;a<A;a++)for(int p=0;p<N;p++)pull[a][w[a%4]][p]=supplied_actions[((w[0]*base+w[1])*A+a)*N+p];
 jcache.clear();
 State s{};fill(s.q,s.q+N,-1);fill(s.iq,s.iq+N,-1);
 for(int y=0;y<N;y++)if(fixedq[y]>=0&&!bind(s,y,fixedq[y]))return;
 for(int b=0;b<B;b++)iota(s.d[b],s.d[b]+N,0);
 // All literal and unspecified form positions use the exact lazy consumer.
 // Injected reset fault exists only in the finite development fault controls.
 if(fault==1&&B>1)for(int p=0;p<N;p++)s.d[1][p]=pull[0][w[0]][p];
 dfs(s);
}
int main(int argc,char**argv){
 if(argc>2)return 4;if(argc==2){ifstream f(argv[1],ios::binary);supplied_actions=vector<uint8_t>(istreambuf_iterator<char>(f),{});if(supplied_actions.empty())return 5;}
 cin>>N>>A>>B>>base>>cap>>limit>>mode>>fault>>skip>>relation_t;
 if(N>NN||B>BB||A>30||A<1)return 2;
 fill(readletter,readletter+N,-1);for(int a=0;a<A;a++){readsite[a]=A<=27?3*a:N*a/A;if(readsite[a]>=N)return 2;readletter[readsite[a]]=a;}
 for(int k=0;k<4;k++){int n;cin>>n;while(n--){int x;cin>>x;dom[k].push_back(x);}}
 for(int y=0;y<N;y++)cin>>fixedq[y];
 for(int b=0;b<B;b++){int n,c;cin>>n>>c;if(n>LL||c>n)return 3;while(n--){int x;cin>>x;ct[b].push_back(x);}while(c--){int x;cin>>x;crib[b].push_back(x);}}
 for(int b=0;b<B;b++)for(int c=b+1;c<B;c++){
  int n=min(ct[b].size(),ct[c].size()),t=0;while(t<n&&ct[b][t]==ct[c][t])t++;fork_at[b][c]=t;
 }
 if(supplied_actions.size()!=(size_t)A*A*A*N)return 5;
 started=chrono::steady_clock::now();keyword(0);
 cout<<"{\"summary\":true,\"words\":"<<words<<",\"nodes\":"<<nodes<<",\"branches\":"<<branches<<",\"prefix_rejected\":"<<prefixreject<<",\"hits\":"<<hits<<",\"legal_keywords\":"<<legalwords.size()<<",\"exhaustive\":"<<(!stopped&&!limited?"true":"false")<<",\"status\":\""<<(stopped?"UNKNOWN":limited?"WITNESS_LIMIT":hits?"EXHAUSTIVE":"EMPTY")<<"\",\"seconds\":"<<seconds()<<",\"relation_checks\":"<<relation_checks<<",\"relation_rejects\":"<<relation_rejects<<",\"reader_checks\":"<<rchecks<<",\"reader_prunes\":"<<rprunes<<",\"joint_checks\":"<<jchecks<<",\"joint_prunes\":"<<jprunes<<",\"joint_states\":"<<jstates<<",\"joint_unknown\":"<<junknown<<",\"joint_reuses\":"<<jreuses<<",\"joint_stored\":"<<jstored<<"}\n";
}
