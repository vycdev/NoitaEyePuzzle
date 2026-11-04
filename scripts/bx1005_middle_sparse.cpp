// Exact puzzle search in the coordinate chart of a copied passage's start.
// Optional plaintext ties are a declared framing predicate, not inferred truth.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <set>
#include <vector>
using namespace std;
constexpr int NN=83, BB=9, PP=1300;
struct Track { array<uint8_t,NN> deck{}; int pos=0; };
struct State {
 array<int16_t,NN> q,owner;
 array<int16_t,PP> val;
 array<Track,BB+1> track;
 array<uint8_t,NN> reset{};
 int stage=0;
};
struct Choice { int letter,site; };
int N,A,B,base,limit,enumerate_unused,fault,skip,anchor,begin_copy,end_copy;
vector<array<int,3>> sparse;
double cap;vector<int> domains[4],ct[BB],crib[BB],fixedq,readers;
int off[BB],classes[PP],parent[PP],total,keyword[4],act[30][NN],inverse_act[30][NN];
int cl[30][30][NN];vector<uint8_t> tables;
uint64_t nodes=0,branches=0,hits=0,started=0,finished=0,stage_nodes[3]{},bydepth[PP]{},frontier[BB+1]{},dead=0,seed_complete=0,reset_complete=0;
uint64_t at_seed_position[200]{},naming_size[NN+1]{};
bool capped=false,limited=false;chrono::steady_clock::time_point t0;
double seconds(){return chrono::duration<double>(chrono::steady_clock::now()-t0).count();}
int root(int x){return parent[x]==x?x:parent[x]=root(parent[x]);}
bool assign(State&s,int lab,int site){
 if(s.q[lab]>=0)return s.q[lab]==site;
 if(s.owner[site]>=0)return false;
 s.q[lab]=site;s.owner[site]=lab;return true;
}
void init_cl(){
 for(int a=0;a<A;a++)for(int v=0;v<base;v++){
  vector<int>T(N);iota(T.begin(),T.end(),0);vector<int> groups[2];
  for(int p=0;p<N;p++)groups[find(readers.begin(),readers.end(),p)==readers.end()].push_back(p);
  for(auto &g:groups){int n=g.size();if(!n)continue;vector<int> route(n);iota(route.begin(),route.end(),0);
   sort(route.begin(),route.end(),[&](int r,int s){return pair<int,int>{(r+a+3*v)%5,(r+2*v+a/3)%n}<pair<int,int>{(s+a+3*v)%5,(s+2*v+a/3)%n};});
   for(int i=0;i<n;i++)T[g[route[i]]]=g[route[(i+1+a%3)%n]];
  }
  for(int p=0;p<N;p++)cl[a][v][p]=T[(p+1)%N];
 }
}
bool active(const State&s,int k){
 if(k==B)return s.stage>0&&s.track[k].pos>0;
 if(k==anchor)return s.track[k].pos<(s.stage==0?end_copy:(int)ct[k].size());
 return s.stage==2&&s.track[k].pos<(int)ct[k].size();
}
int body(int k){return k==B?anchor:k;}
int position(const State&s,int k){return s.track[k].pos-(k==B);}
vector<Choice> choices(const State&s,int k){
 int b=body(k),p=position(s,k),lab=ct[b][p],known=s.val[classes[off[b]+p]];
 const auto&d=s.track[k].deck;vector<Choice> out;
 for(int a=0;a<A;a++)if(known<0||known==a){
  int site=d[k==B?inverse_act[a][readers[a]]:readers[a]];
  if((s.q[lab]>=0&&s.q[lab]!=site)||(s.owner[site]>=0&&s.owner[site]!=lab))continue;
  out.push_back({a,site});
 }
 return out;
}
bool take(State&s,int k,Choice c){
 int b=body(k),p=position(s,k),lab=ct[b][p],id=classes[off[b]+p];
 if(s.val[id]>=0&&s.val[id]!=c.letter)return false;
 if(!assign(s,lab,c.site))return false;s.val[id]=c.letter;
 auto old=s.track[k].deck;
 for(int i=0;i<N;i++)s.track[k].deck[i]=old[k==B?inverse_act[c.letter][i]:act[c.letter][i]];
 s.track[k].pos+=(k==B?-1:1);return true;
}
bool promote(State&s){
 if(s.stage==0&&s.track[anchor].pos==end_copy){s.stage=1;seed_complete++;}
 if(s.stage==1&&s.track[B].pos==0){
  s.reset=s.track[B].deck;
  for(int y=0;y<N;y++)if(fixedq[y]>=0&&!assign(s,y,s.reset[fixedq[y]]))return false;
  for(int b=0;b<B;b++)if(b!=anchor)s.track[b].deck=s.reset;
  s.stage=2;reset_complete++;
 }
 return true;
}
void emit(const State&s){
 int inv[NN];for(int i=0;i<N;i++)inv[s.reset[i]]=i;
 vector<int> q(N,-1),labels,sites;bool used[NN]{};
 for(int y=0;y<N;y++)if(s.q[y]>=0){q[y]=inv[s.q[y]];used[q[y]]=true;}else labels.push_back(y);
 for(int i=0;i<N;i++)if(!used[i])sites.push_back(i);
 do{
  for(int i=0;i<(int)labels.size();i++)q[labels[i]]=sites[i];
  cout<<"{\"w\":[";for(int i=0;i<4;i++)cout<<(i?",":"")<<keyword[i];cout<<"],\"q\":[";
  for(int i=0;i<N;i++)cout<<(i?",":"")<<q[i];cout<<"],\"unseen\":"<<labels.size()<<",\"text\":[";
  for(int b=0;b<B;b++){cout<<(b?",":"")<<"[";for(int p=0;p<(int)ct[b].size();p++)cout<<(p?",":"")<<s.val[classes[off[b]+p]];cout<<"]";}cout<<"]}\n";
  hits++;if(hits>=(uint64_t)limit){limited=true;return;}
 }while(enumerate_unused&&next_permutation(sites.begin(),sites.end()));
}
void dfs(State s,int depth){
 nodes++;stage_nodes[s.stage]++;bydepth[depth]++;
 if((nodes&1023)==0&&seconds()>=cap){capped=true;return;}
 while(true){
  if(!promote(s)){dead++;return;}
  bool changed=false;int chosen=-1;vector<Choice> best;
  // Every singleton is propagated before a branching decision; ties propagate
  // through all copy classes by a common letter variable.
  for(int k=0;k<=B;k++)if(active(s,k)){
   auto cc=choices(s,k);if(cc.empty()){dead++;return;}
   if(cc.size()==1){if(!take(s,k,cc[0]))abort();changed=true;break;}
   if(chosen<0||cc.size()<best.size()||(cc.size()==best.size()&&k==B)){chosen=k;best=std::move(cc);}
  }
  if(changed)continue;
  if(chosen<0){if(s.stage!=2)abort();emit(s);return;}
  frontier[chosen]++;
  if(s.stage==0)at_seed_position[s.track[anchor].pos]++;
  naming_size[count_if(s.q.begin(),s.q.begin()+N,[](int x){return x>=0;})]++;
  for(auto c:best){State child=s;if(!take(child,chosen,c))abort();branches++;dfs(std::move(child),depth+1);if(capped||limited)return;}
  return;
 }
}
void words(int k){
 if(capped||limited)return;
 if(k<4){for(int v:domains[k]){keyword[k]=v;words(k+1);if(capped||limited)return;}return;}
 int index=((keyword[0]*base+keyword[1])*base+keyword[2])*base+keyword[3];if(fault==2&&index==skip)return;
 if(seconds()>=cap){capped=true;return;}started++;
 for(int a=0;a<A;a++)for(int i=0;i<N;i++)act[a][i]=tables.empty()?cl[a][keyword[a%4]][i]:tables[((keyword[0]*A+keyword[1])*A+a)*N+i];
 for(int a=0;a<A;a++)for(int i=0;i<N;i++)inverse_act[a][act[a][i]]=i;
 State s;s.q.fill(-1);s.owner.fill(-1);s.val.fill(-1);
 for(int b=0;b<B;b++)for(int p=0;p<(int)crib[b].size();p++){
  int id=classes[off[b]+p];if(s.val[id]>=0&&s.val[id]!=crib[b][p]){finished++;return;}s.val[id]=crib[b][p];
 }
 for(auto x:sparse){int id=classes[off[x[0]]+x[1]];if(s.val[id]>=0&&s.val[id]!=x[2]){finished++;return;}s.val[id]=x[2];}
 for(int k=0;k<=B;k++){iota(s.track[k].deck.begin(),s.track[k].deck.begin()+N,0);s.track[k].pos=0;}
 s.track[anchor].pos=begin_copy;s.track[B].pos=begin_copy;
 dfs(std::move(s),0);if(!capped&&!limited)finished++;
}
int main(int argc,char**argv){
 if(argc!=2)return 2;if(string(argv[1])!="-"){ifstream f(argv[1],ios::binary);tables=vector<uint8_t>(istreambuf_iterator<char>(f),{});if(tables.empty())return 3;}
 ios::sync_with_stdio(false);cin.tie(nullptr);
 cin>>N>>A>>B>>base>>cap>>limit>>enumerate_unused>>fault>>skip;
 if(N>NN||A>30||base>30||B>BB)return 4;
 for(int a=0;a<A;a++)readers.push_back(A<=27?3*a:N*a/A);
 if(readers.back()>=N)return 5;
 for(int k=0;k<4;k++){int n;cin>>n;while(n--){int v;cin>>v;domains[k].push_back(v);}}
 fixedq.resize(N);for(int&v:fixedq)cin>>v;total=0;
 for(int b=0;b<B;b++){int n,k;cin>>n>>k;off[b]=total;total+=n;ct[b].resize(n);crib[b].resize(k);for(int&v:ct[b])cin>>v;for(int&v:crib[b])cin>>v;}
 if(total>PP)return 6;iota(parent,parent+total,0);
 int pairs;cin>>anchor>>begin_copy>>end_copy>>pairs;
 if(anchor<0||anchor>=B||begin_copy<0||begin_copy>=end_copy||end_copy>(int)ct[anchor].size())return 7;
 while(pairs--){int b,s,c,t,n;cin>>b>>s>>c>>t>>n;for(int j=0;j<n;j++)parent[root(off[c]+t+j)]=root(off[b]+s+j);}
 for(int i=0;i<total;i++)classes[i]=root(i);
 int ns;cin>>ns;while(ns--){array<int,3>x;cin>>x[0]>>x[1]>>x[2];sparse.push_back(x);}
 if(!cin)return 8;init_cl();t0=chrono::steady_clock::now();words(0);
 cout<<"{\"summary\":true,\"status\":\""<<(capped?"UNKNOWN":limited?"WITNESS_LIMIT":hits?"EXHAUSTIVE":"EMPTY")<<"\",\"nodes\":"<<nodes<<",\"branches\":"<<branches<<",\"hits\":"<<hits<<",\"words\":"<<started<<",\"keywords_finished\":"<<finished<<",\"exhaustive\":"<<(!capped&&!limited?"true":"false")<<",\"seconds\":"<<seconds()<<",\"dead\":"<<dead<<",\"seed_completions\":"<<seed_complete<<",\"reset_connections\":"<<reset_complete;
 auto arr=[&](const char*n,uint64_t*p,int z){cout<<",\""<<n<<"\":[";for(int i=0;i<z;i++)cout<<(i?",":"")<<p[i];cout<<"]";};
 arr("seed_branch_positions",at_seed_position,200);arr("bound_naming_sizes",naming_size,N+1);arr("stage_nodes",stage_nodes,3);arr("by_depth",bydepth,min(total+1,PP));arr("branch_frontier",frontier,B+1);cout<<"}\n";
}
