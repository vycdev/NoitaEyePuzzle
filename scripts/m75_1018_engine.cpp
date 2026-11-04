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

int proposal=0,component[BB][LL];
vector<vector<pair<int,int>>> members;
uint64_t tie_rejects=0,prior_rejects=0,ac_checks=0,ac_removed=0,first_hit_nodes=0;
uint64_t named_hist[84]{},word_nodes[901]{};int max_named=0,last_word0=-1,last_word1=-1;
bool naming_ok(const State&s){
 if(proposal==3){for(int y=0;y<min(8,N);y++)if(s.q[y]>=0&&s.q[y]!=y)return false;}
 if(proposal==4){
  int K=min(12,N),prev=-1,prevlabel=-1;
  for(int y=0;y<K;y++)if(s.q[y]>=0){
   int p=s.q[y];if(p<=prev)return false;
   int free=0;for(int v=prev+1;v<p;v++)if(s.iq[v]<0)free++;
   if(free<y-prevlabel-1)return false;prev=p;prevlabel=y;
  }
  int free=0;for(int v=prev+1;v<N;v++)if(s.iq[v]<0)free++;
  if(free<K-prevlabel-1)return false;
 }
 if(proposal==5){
  int K=min(6,N),pivot=-1;for(int y=0;y<K;y++)if(s.q[y]>=0){pivot=y;break;}
  if(pivot<0)return true;
  bool any=false;
  for(int a=1;a<N;a++)if(gcd(a,N)==1){
   int b=(s.q[pivot]-a*pivot)%N;if(b<0)b+=N;bool ok=true;
   for(int y=0;y<K;y++){int p=(a*y+b)%N;
    if((s.q[y]>=0&&s.q[y]!=p)||(s.iq[p]>=0&&s.iq[p]!=y)){ok=false;break;}
   }
   if(ok){any=true;break;}
  }
  if(!any)return false;
 }
 return true;
}
bool literal_ok(const State&s,int b,int t,int a){
 if(t<(int)crib[b].size()&&crib[b][t]>=0&&crib[b][t]!=a)return false;
 if(proposal==1||proposal==6){
  for(auto [c,u]:members[component[b][t]]){
   if(u<s.t[c]&&s.text[c][u]!=a){tie_rejects++;return false;}
   if(u<(int)crib[c].size()&&crib[c][u]>=0&&crib[c][u]!=a){tie_rejects++;return false;}
  }
 }
 return true;
}
bool arc_domains(const State&s,uint32_t*domains){
 for(int b=0;b<B;b++){
  domains[b]=0;if(s.t[b]>=(int)ct[b].size())continue;
  for(int a=0;a<A;a++)if(literal_ok(s,b,s.t[b],a)&&s.iq[s.d[b][readsite[a]]]<0)domains[b]|=1u<<a;
  if(!domains[b])return false;
 }
 if(proposal!=2)return true;
 bool change=true;
 while(change){change=false;
  for(int b=0;b<B;b++)if(domains[b])for(int c=0;c<B;c++)if(c!=b&&domains[c]){
   uint32_t old=domains[b];int t=s.t[b],u=s.t[c];
   int y=ct[b][t],z=ct[c][u],f=b<c?fork_at[b][c]:fork_at[c][b];
   for(int a=0;a<A;a++)if(domains[b]&(1u<<a)){
    bool supported=false;int p=s.d[b][readsite[a]];
    for(int d=0;d<A;d++)if(domains[c]&(1u<<d)){
     ac_checks++;int q=s.d[c][readsite[d]];
     bool ok=((y==z)==(p==q));
     if(t==u&&t<f)ok=ok&&a==d;
     if(t==u&&t==f)ok=ok&&a!=d;
     if(ok){supported=true;break;}
    }
    if(!supported){domains[b]&=~(1u<<a);ac_removed++;}
   }
   if(!domains[b])return false;
   if(domains[b]!=old)change=true;
  }
 }
 return true;
}

bool bind(State &s,int y,int p){
 if(s.q[y]>=0)return s.q[y]==p;
 if(s.iq[p]>=0)return false;
 s.q[y]=p;s.iq[p]=y;if(!naming_ok(s)){prior_rejects++;return false;}return true;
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
  for(int y=0;y<N;y++)s.iq[s.q[y]]=y;
  if(!naming_ok(s))continue;
  if(!first_hit_nodes)first_hit_nodes=nodes;
  hits++;legalwords.insert({w[0],w[1],w[2],w[3]});
  cout<<"{\"w\":[";for(int k=0;k<4;k++)cout<<(k?",":"")<<w[k];cout<<"],\"q\":[";
  for(int y=0;y<N;y++)cout<<(y?",":"")<<s.q[y];cout<<"],\"unseen\":"<<labels.size()<<",\"text\":[";
  for(int b=0;b<B;b++){cout<<(b?",":"")<<"[";for(int t=0;t<s.t[b];t++)cout<<(t?",":"")<<(int)s.text[b][t];cout<<"]";}cout<<"]}\n";
  if(hits>=(uint64_t)limit){limited=true;return;}
  if(mode!=1)return;
 }while(next_permutation(sites.begin(),sites.end()));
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
void dfs(State s){
 if(stopped||limited)return;
 nodes++;int named=0;for(int y=0;y<N;y++)named+=s.q[y]>=0;named_hist[named]++;max_named=max(max_named,named);word_nodes[w[0]*A+w[1]]++;if((nodes&1023)==0&&timeout())return;
 if(!relations(s))return;
 bool change=true;
 while(change){change=false;
  for(int b=0;b<B;b++)while(s.t[b]<(int)ct[b].size()){
   int y=ct[b][s.t[b]],p=s.q[y];if(p<0)break;
   int pos=0;while(pos<N&&s.d[b][pos]!=p)pos++;
   if(readletter[pos]<0)return;int a=readletter[pos];
   if(!literal_ok(s,b,s.t[b],a))return;
   advance(s,b,a);if(!relations(s))return;change=true;
  }
 }
 bool done=true;for(int b=0;b<B;b++)if(s.t[b]<(int)ct[b].size())done=false;
 if(done){emit(s);return;}
 // Intersect every simultaneous frontier for each new label; choose MRV.
 uint32_t candidate[BB];if(!arc_domains(s,candidate))return;
 bool seen[NN]={};int besty=-1,bestcount=N+1,bestocc=0;vector<int> bestsites;
 for(int b=0;b<B;b++)if(s.t[b]<(int)ct[b].size()){
  int y=ct[b][s.t[b]];if(seen[y])continue;seen[y]=true;
  bool allowed[NN];fill(allowed,allowed+N,true);int occ=0;
  for(int c=0;c<B;c++)if(s.t[c]<(int)ct[c].size()&&ct[c][s.t[c]]==y){
   occ++;bool here[NN]={};
   for(int a=0;a<A;a++)if(candidate[c]&(1u<<a)){int p=s.d[c][readsite[a]];if(s.iq[p]<0)here[p]=true;}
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
 if(timeout())return;words++;last_word0=w[0];last_word1=w[1];
 if(!supplied_actions.empty())for(int a=0;a<A;a++)for(int p=0;p<N;p++)pull[a][w[a%4]][p]=supplied_actions[((w[0]*base+w[1])*A+a)*N+p];
 State s{};fill(s.q,s.q+N,-1);fill(s.iq,s.iq+N,-1);
 for(int y=0;y<N;y++)if(fixedq[y]>=0&&!bind(s,y,fixedq[y]))return;
 if(proposal==3)for(int y=0;y<min(8,N);y++)if(!bind(s,y,y))return;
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
 int count=0;cin>>proposal>>count;vector<int>parent(B*LL);iota(parent.begin(),parent.end(),0);
 auto root=[&](int x){while(parent[x]!=x){parent[x]=parent[parent[x]];x=parent[x];}return x;};
 while(count--){int b,t,c,u;cin>>b>>t>>c>>u;if(b<0||b>=B||c<0||c>=B||t<0||u<0||t>=(int)ct[b].size()||u>=(int)ct[c].size())return 6;parent[root(c*LL+u)]=root(b*LL+t);}
 members.resize(B*LL);for(int b=0;b<B;b++)for(int t=0;t<(int)ct[b].size();t++){int r=root(b*LL+t);component[b][t]=r;members[r].emplace_back(b,t);}
 for(int b=0;b<B;b++)for(int c=b+1;c<B;c++){
  int n=min(ct[b].size(),ct[c].size()),t=0;while(t<n&&ct[b][t]==ct[c][t])t++;fork_at[b][c]=t;
 }
 if(supplied_actions.size()!=(size_t)A*A*A*N)return 5;
 started=chrono::steady_clock::now();keyword(0);
 cout<<"{\"summary\":true,\"words\":"<<words<<",\"nodes\":"<<nodes<<",\"branches\":"<<branches<<",\"prefix_rejected\":"<<prefixreject<<",\"hits\":"<<hits<<",\"legal_keywords\":"<<legalwords.size()<<",\"exhaustive\":"<<(!stopped&&!limited?"true":"false")<<",\"status\":\""<<(stopped?"UNKNOWN":limited?"WITNESS_LIMIT":hits?"EXHAUSTIVE":"EMPTY")<<"\",\"seconds\":"<<seconds()<<",\"relation_checks\":"<<relation_checks<<",\"relation_rejects\":"<<relation_rejects<<",\"tie_rejects\":"<<tie_rejects<<",\"prior_rejects\":"<<prior_rejects<<",\"ac_checks\":"<<ac_checks<<",\"ac_removed\":"<<ac_removed<<",\"first_hit_nodes\":"<<first_hit_nodes<<",\"max_named\":"<<max_named<<",\"last_keyword\":["<<last_word0<<","<<last_word1<<"],\"named_hist\":[";
 for(int i=0;i<=N;i++)cout<<(i?",":"")<<named_hist[i];cout<<"],\"word_nodes\":[";
 for(int i=0;i<A*A;i++)cout<<(i?",":"")<<word_nodes[i];cout<<"]}\n";
}
