// Exact lazy card naming for the Noita puzzle's short CL action-key prior.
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
struct State {int16_t q[NN],iq[NN]; uint8_t d[BB][NN],text[BB][LL];int t[BB],errors[BB];};
int N,A,B,base,mode,fault,limit,skip,budget,orth;double cap;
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
 if(fault!=1&&s.iq[p]>=0)return false;
 s.q[y]=p;s.iq[p]=y;return true;
}
int classid(int a){
 if(!orth)return a;
 if(a==22)return 21; // v/w
 if(a==10)return 2;  // c/k
 if(A==30){if(a==26||a==28)return 0;if(a==27)return 14;} // a/ä/å, o/ö
 return a;
}
int cost(int expected,int actual){return expected<0?0:(fault==3?0:classid(expected)!=classid(actual));}
bool admissible(const State&s,int b,int a){return s.t[b]>=(int)crib[b].size()||s.errors[b]+cost(crib[b][s.t[b]],a)<=budget;}
void advance(State &s,int b,int a){
 if(s.t[b]<(int)crib[b].size())s.errors[b]+=cost(crib[b][s.t[b]],a);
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
  for(int b=0;b<B;b++){cout<<(b?",":"")<<"[";for(int t=0;t<s.t[b];t++)cout<<(t?",":"")<<(int)s.text[b][t];cout<<"]";}cout<<"]";
  if(budget||orth){cout<<",\"errors\":[";for(int b=0;b<B;b++)cout<<(b?",":"")<<s.errors[b];cout<<"],\"corrections\":[";bool first=true;
   for(int b=0;b<B;b++)for(int t=0;t<(int)crib[b].size();t++)if(crib[b][t]>=0&&crib[b][t]!=s.text[b][t]){cout<<(first?"":",")<<"["<<b<<","<<t<<","<<crib[b][t]<<","<<(int)s.text[b][t]<<","<<cost(crib[b][t],s.text[b][t])<<"]";first=false;}cout<<"]";}
  cout<<"}\n";
  if(hits>=(uint64_t)limit){limited=true;return;}
 }while(mode==1&&next_permutation(sites.begin(),sites.end()));
}
void dfs(State s){
 if(stopped||limited)return;
 nodes++;if((nodes&1023)==0&&timeout())return;
 bool change=true;
 while(change){change=false;
  for(int b=0;b<B;b++)while(s.t[b]<(int)ct[b].size()){
   int y=ct[b][s.t[b]],p=s.q[y];if(p<0)break;
   int pos=0;while(pos<N&&s.d[b][pos]!=p)pos++;
   if(readletter[pos]<0)return;int a=readletter[pos];
   if(!admissible(s,b,a))return;
   advance(s,b,a);change=true;
  }
 }
 bool done=true;for(int b=0;b<B;b++)if(s.t[b]<(int)ct[b].size())done=false;
 if(done){emit(s);return;}
 // Intersect every simultaneous frontier for each new label; choose MRV.
 bool seen[NN]={};int besty=-1,bestcount=N+1,bestocc=0;vector<int> bestsites;
 for(int b=0;b<B;b++)if(s.t[b]<(int)ct[b].size()){
  int y=ct[b][s.t[b]];if(seen[y])continue;seen[y]=true;
  bool allowed[NN];fill(allowed,allowed+N,true);int occ=0;
  for(int c=0;c<B;c++)if(s.t[c]<(int)ct[c].size()&&ct[c][s.t[c]]==y){
   occ++;bool here[NN]={};
   for(int a=0;a<A;a++)if(admissible(s,c,a)){int p=s.d[c][readsite[a]];if(s.iq[p]<0)here[p]=true;}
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
 int index=((w[0]*base+w[1])*base+w[2])*base+w[3];if(fault==2&&index==skip)return;
 if((words&255)==0&&timeout())return;words++;
 if(!supplied_actions.empty())for(int a=0;a<A;a++)for(int p=0;p<N;p++)pull[a][w[a%4]][p]=supplied_actions[((w[0]*base+w[1])*A+a)*N+p];
 State s{};fill(s.q,s.q+N,-1);fill(s.iq,s.iq+N,-1);
 for(int y=0;y<N;y++)if(fixedq[y]>=0&&!bind(s,y,fixedq[y]))return;
 for(int b=0;b<B;b++)iota(s.d[b],s.d[b]+N,0);
 // Every supplied path is checked before latent-letter search.
 if(budget==0&&!orth)for(int b=0;b<B;b++)for(int a:crib[b]){
  if(a<0)break;int y=ct[b][s.t[b]],p=s.d[b][readsite[a]];if(!bind(s,y,p)){prefixreject++;return;}advance(s,b,a);
 }
 dfs(s);
}
int main(int argc,char**argv){
 if(argc>2)return 4;if(argc==2){ifstream f(argv[1],ios::binary);supplied_actions=vector<uint8_t>(istreambuf_iterator<char>(f),{});if(supplied_actions.empty())return 5;}
 cin>>N>>A>>B>>base>>cap>>limit>>mode>>fault>>skip>>budget>>orth;
 if(N>NN||B>BB||A>30||A<1)return 2;
 fill(readletter,readletter+N,-1);for(int a=0;a<A;a++){readsite[a]=A<=27?3*a:N*a/A;if(readsite[a]>=N)return 2;readletter[readsite[a]]=a;}
 for(int k=0;k<4;k++){int n;cin>>n;while(n--){int x;cin>>x;dom[k].push_back(x);}}
 for(int y=0;y<N;y++)cin>>fixedq[y];
 for(int b=0;b<B;b++){int n,c;cin>>n>>c;if(n>LL||c>n)return 3;while(n--){int x;cin>>x;ct[b].push_back(x);}while(c--){int x;cin>>x;crib[b].push_back(x);}}
 for(int a=0;a<A;a++)for(int v=0;v<base;v++){
  vector<int>T(N);iota(T.begin(),T.end(),0);vector<int> bank,other;
  for(int p=0;p<N;p++)if(readletter[p]>=0)bank.push_back(p);else other.push_back(p);
  for(auto group:{bank,other}){int n=group.size();vector<int>route(n);iota(route.begin(),route.end(),0);
   sort(route.begin(),route.end(),[&](int r,int t){return pair<int,int>{(r+a+3*v)%5,(r+2*v+a/3)%n}<pair<int,int>{(t+a+3*v)%5,(t+2*v+a/3)%n};});
   for(int i=0;i<n;i++)T[group[route[i]]]=group[route[(i+1+a%3)%n]];
  }
  for(int p=0;p<N;p++)pull[a][v][p]=T[(p+1)%N];
 }
 started=chrono::steady_clock::now();keyword(0);
 cout<<"{\"summary\":true,\"words\":"<<words<<",\"nodes\":"<<nodes<<",\"branches\":"<<branches<<",\"prefix_rejected\":"<<prefixreject<<",\"hits\":"<<hits<<",\"legal_keywords\":"<<legalwords.size()<<",\"exhaustive\":"<<(!stopped&&!limited?"true":"false")<<",\"status\":\""<<(stopped?"UNKNOWN":limited?"WITNESS_LIMIT":hits?"EXHAUSTIVE":"EMPTY")<<"\",\"seconds\":"<<seconds();if(budget||orth){cout<<",\"last_keyword\":[";for(int k=0;k<4;k++)cout<<(k?",":"")<<w[k];cout<<"]";}cout<<"}\n";
}
