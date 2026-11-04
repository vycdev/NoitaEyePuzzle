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
#include <string>
#include <unordered_map>
#include <sqlite3.h>
#include <sys/resource.h>
#include <filesystem>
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
int meet; vector<array<int,3>> sparse; string spillpath;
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

// Normalize only bound names. Equality of full arbitrary name completions
// would be unsound; collision checks below retain precisely legal unions.
uint64_t forward_nodes=0,backward_nodes=0,forward_rows=0,backward_rows=0;
uint64_t probes=0,candidates=0,joins=0,join_reject=0,spills=0,table_bytes=0,disk_bytes=0;
uint64_t forward_depth[PP]{},backward_position[PP]{},seed_position[PP]{};
uint64_t max_forward_rows=0,peak_rss=0; bool resourcecap=false;
size_t memory_limit=64ull*1024*1024,disk_limit=2ull*1024*1024*1024;
vector<int> keylabels,keyclasses;
unordered_multimap<string,string> hashrows;
sqlite3* db=nullptr; sqlite3_stmt *ins=nullptr,*query=nullptr;
State forward_base;
void sqlcheck(int x){if(x!=SQLITE_OK&&x!=SQLITE_DONE&&x!=SQLITE_ROW){cerr<<"SQLite puzzle spill error "<<x<<"\n";exit(20);}}
void sqlrun(const char*s){sqlcheck(sqlite3_exec(db,s,nullptr,nullptr,nullptr));}
bool checkcap(){
 if((nodes&1023)==0){
  struct rusage r{};getrusage(RUSAGE_SELF,&r);
#ifdef __APPLE__
  peak_rss=max(peak_rss,(uint64_t)r.ru_maxrss);
#else
  peak_rss=max(peak_rss,(uint64_t)r.ru_maxrss*1024);
#endif
  if(peak_rss>384ull*1024*1024){resourcecap=true;capped=true;}
  if(seconds()>=cap)capped=true;
 }
 return capped||limited;
}
string key(const State&s,int track){
 int inv[NN];for(int i=0;i<N;i++)inv[s.track[track].deck[i]]=i;
 string result;result.reserve(keylabels.size()+keyclasses.size());
 for(int y:keylabels){if(s.q[y]<0)abort();result.push_back((char)inv[s.q[y]]);}
 for(int id:keyclasses){if(s.val[id]<0)abort();result.push_back((char)s.val[id]);}
 return result;
}
void disk_insert(const string&k,const string&p){
 sqlcheck(sqlite3_bind_blob(ins,1,k.data(),(int)k.size(),SQLITE_TRANSIENT));
 sqlcheck(sqlite3_bind_blob(ins,2,p.data(),(int)p.size(),SQLITE_TRANSIENT));
 sqlcheck(sqlite3_step(ins));sqlcheck(sqlite3_reset(ins));sqlite3_clear_bindings(ins);
 disk_bytes+=k.size()+p.size()+48;
 if(disk_bytes>disk_limit){capped=true;resourcecap=true;}
}
void start_spill(){
 if(db)return;
 std::filesystem::remove(spillpath);
 sqlcheck(sqlite3_open(spillpath.c_str(),&db));
 sqlrun("PRAGMA journal_mode=OFF; PRAGMA synchronous=OFF; PRAGMA cache_size=-16384; PRAGMA temp_store=FILE;");
 sqlrun("CREATE TABLE states(k BLOB,p BLOB); BEGIN;");
 sqlcheck(sqlite3_prepare_v2(db,"INSERT INTO states VALUES(?,?)",-1,&ins,nullptr));
 for(const auto&row:hashrows)disk_insert(row.first,row.second);
 hashrows.clear();hashrows.rehash(0);spills++;
}
void store(const State&s,const string&path){
 string k=key(s,anchor);forward_rows++;max_forward_rows=max(max_forward_rows,forward_rows);
 if(!db&&table_bytes+k.size()+path.size()+160>memory_limit)start_spill();
 if(db)disk_insert(k,path);else{table_bytes+=k.size()+path.size()+160;hashrows.emplace(std::move(k),path);}
}
void forward_walk(State s,string path){
 nodes++;forward_nodes++;forward_depth[s.track[anchor].pos]++;if(checkcap())return;
 if(s.track[anchor].pos==meet){store(s,path);return;}
 auto cc=choices(s,anchor);
 for(auto c:cc){State child=s;if(!take(child,anchor,c))abort();string p=path;p.push_back((char)c.letter);forward_walk(std::move(child),std::move(p));if(capped||limited)return;}
}
void joinrow(const State&back,const string&path){
 candidates++;State f=forward_base;
 for(unsigned char a:path){auto cc=choices(f,anchor);bool ok=false;for(auto c:cc)if(c.letter==a){ok=take(f,anchor,c);break;}if(!ok)abort();}
 int inv[NN],T[NN];for(int i=0;i<N;i++)inv[back.track[B].deck[i]]=i;
 for(int i=0;i<N;i++)T[i]=f.track[anchor].deck[inv[i]];
 for(int y=0;y<N;y++)if(back.q[y]>=0&&!assign(f,y,T[back.q[y]])){join_reject++;return;}
 for(int id=0;id<total;id++)if(back.val[id]>=0){if(f.val[id]>=0&&f.val[id]!=back.val[id]){join_reject++;return;}f.val[id]=back.val[id];}
 for(int i=0;i<N;i++)f.track[anchor].deck[i]=T[back.track[anchor].deck[i]];
 f.track[anchor].pos=end_copy;f.track[B].pos=0;f.stage=2;
 joins++;reset_complete++;
 dfs(std::move(f),0);
}
void probe(const State&s){
 backward_rows++;probes++;string k=key(s,B);
 if(db){
  sqlcheck(sqlite3_bind_blob(query,1,k.data(),(int)k.size(),SQLITE_TRANSIENT));int rc;
  while((rc=sqlite3_step(query))==SQLITE_ROW){const char*p=(const char*)sqlite3_column_blob(query,0);int n=sqlite3_column_bytes(query,0);joinrow(s,string(p?p:"",n));if(capped||limited)break;}
  if(rc!=SQLITE_DONE&&rc!=SQLITE_ROW)sqlcheck(rc);
  sqlcheck(sqlite3_reset(query));sqlite3_clear_bindings(query);
 }else{
  auto range=hashrows.equal_range(k);for(auto it=range.first;it!=range.second;++it){joinrow(s,it->second);if(capped||limited)break;}
 }
}
void backward_walk(State s){
 nodes++;backward_nodes++;backward_position[s.track[B].pos]++;if(checkcap())return;
 if(s.track[B].pos==meet){probe(s);return;}
 auto cc=choices(s,B);
 for(auto c:cc){State child=s;if(!take(child,B,c))abort();backward_walk(std::move(child));if(capped||limited)return;}
}
void seed_walk(State s){
 nodes++;stage_nodes[0]++;seed_position[s.track[anchor].pos]++;if(checkcap())return;
 if(s.track[anchor].pos==end_copy){seed_complete++;s.stage=1;backward_walk(std::move(s));return;}
 auto cc=choices(s,anchor);
 for(auto c:cc){State child=s;if(!take(child,anchor,c))abort();seed_walk(std::move(child));if(capped||limited)return;}
}
bool known_values(State&s){
 s.val.fill(-1);
 for(int b=0;b<B;b++)for(int p=0;p<(int)crib[b].size();p++){
  int id=classes[off[b]+p];if(s.val[id]>=0&&s.val[id]!=crib[b][p])return false;s.val[id]=crib[b][p];
 }
 for(auto x:sparse){int id=classes[off[x[0]]+x[1]];if(s.val[id]>=0&&s.val[id]!=x[2])return false;s.val[id]=x[2];}
 return true;
}
void run_bridge(){
 hashrows.clear();hashrows.rehash(0);table_bytes=0;disk_bytes=0;keylabels.clear();keyclasses.clear();
 State f{};f.q.fill(-1);f.owner.fill(-1);if(!known_values(f))return;f.stage=2;
 iota(f.reset.begin(),f.reset.begin()+N,0);
 for(int b=0;b<=B;b++){iota(f.track[b].deck.begin(),f.track[b].deck.begin()+N,0);f.track[b].pos=0;}
 for(int y=0;y<N;y++)if(fixedq[y]>=0&&!assign(f,y,fixedq[y]))return;
 for(int b=0;b<B;b++)for(int p=0;p<min((int)crib[b].size(),b==anchor?meet:(int)crib[b].size());p++){
  auto cc=choices(f,b);if(cc.empty())return;if(cc.size()!=1)abort();if(!take(f,b,cc[0]))abort();
 }
 bool fs[NN]{},bs[NN]{},fv[PP]{},bv[PP]{};
 for(int y=0;y<N;y++)fs[y]=f.q[y]>=0;
 for(int p=f.track[anchor].pos;p<meet;p++){fs[ct[anchor][p]]=true;fv[classes[off[anchor]+p]]=true;}
 for(int p=meet;p<end_copy;p++){bs[ct[anchor][p]]=true;bv[classes[off[anchor]+p]]=true;}
 // All known classes appear on both sides and are checked before enumeration.
 for(int i=0;i<total;i++)if(f.val[i]>=0)fv[i]=bv[i]=true;
 for(int y=0;y<N;y++)if(fs[y]&&bs[y])keylabels.push_back(y);
 for(int id=0;id<total;id++)if(fv[id]&&bv[id]&&f.val[id]<0)keyclasses.push_back(id);
 forward_base=f;forward_walk(std::move(f),"");
 if(db&&!capped){
  sqlite3_finalize(ins);ins=nullptr;sqlrun("COMMIT; CREATE INDEX by_key ON states(k);");
  sqlcheck(sqlite3_prepare_v2(db,"SELECT p FROM states WHERE k=?",-1,&query,nullptr));
  disk_bytes=std::filesystem::file_size(spillpath);
  if(disk_bytes>disk_limit){capped=true;resourcecap=true;}
 }
 if(!capped&&max_forward_rows){
  State s{};s.q.fill(-1);s.owner.fill(-1);if(!known_values(s))abort();s.stage=0;
  for(int b=0;b<=B;b++)iota(s.track[b].deck.begin(),s.track[b].deck.begin()+N,0);
  s.track[anchor].pos=begin_copy;s.track[B].pos=begin_copy;seed_walk(std::move(s));
 }
 if(ins){sqlite3_finalize(ins);ins=nullptr;}if(query){sqlite3_finalize(query);query=nullptr;}
 if(db){sqlite3_close(db);db=nullptr;disk_bytes=std::filesystem::file_size(spillpath);}
 hashrows.clear();hashrows.rehash(0);
}
void words(int k){
 if(capped||limited)return;
 if(k<4){for(int v:domains[k]){keyword[k]=v;words(k+1);if(capped||limited)return;}return;}
 int index=((keyword[0]*base+keyword[1])*base+keyword[2])*base+keyword[3];if(fault==2&&index==skip)return;
 if(seconds()>=cap){capped=true;return;}started++;
 for(int a=0;a<A;a++)for(int i=0;i<N;i++)act[a][i]=tables.empty()?cl[a][keyword[a%4]][i]:tables[((keyword[0]*A+keyword[1])*A+a)*N+i];
 for(int a=0;a<A;a++)for(int i=0;i<N;i++)inverse_act[a][act[a][i]]=i;
 run_bridge();if(!capped&&!limited)finished++;
}
int main(int argc,char**argv){
 if(argc<3||argc>4)return 2;spillpath=argv[2];if(argc==4)memory_limit=stoull(argv[3]);if(string(argv[1])!="-"){ifstream f(argv[1],ios::binary);tables=vector<uint8_t>(istreambuf_iterator<char>(f),{});if(tables.empty())return 3;}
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
 int ns;cin>>meet>>ns;while(ns--){array<int,3>x;cin>>x[0]>>x[1]>>x[2];sparse.push_back(x);}
 if(meet<0||meet>begin_copy)return 9;
 if(!cin)return 8;init_cl();t0=chrono::steady_clock::now();words(0);
 cout<<"{\"summary\":true,\"status\":\""<<(capped?"UNKNOWN":limited?"WITNESS_LIMIT":hits?"EXHAUSTIVE":"EMPTY")<<"\",\"nodes\":"<<nodes<<",\"branches\":"<<branches<<",\"hits\":"<<hits<<",\"words\":"<<started<<",\"keywords_finished\":"<<finished<<",\"exhaustive\":"<<(!capped&&!limited?"true":"false")<<",\"seconds\":"<<seconds()<<",\"dead\":"<<dead<<",\"seed_completions\":"<<seed_complete<<",\"reset_connections\":"<<reset_complete;
 auto arr=[&](const char*n,uint64_t*p,int z){cout<<",\""<<n<<"\":[";for(int i=0;i<z;i++)cout<<(i?",":"")<<p[i];cout<<"]";};
 cout<<",\"forward_nodes\":"<<forward_nodes<<",\"backward_nodes\":"<<backward_nodes<<",\"forward_rows\":"<<forward_rows<<",\"backward_rows\":"<<backward_rows<<",\"probes\":"<<probes<<",\"hash_candidates\":"<<candidates<<",\"joins\":"<<joins<<",\"join_rejects\":"<<join_reject<<",\"spills\":"<<spills<<",\"estimated_table_bytes\":"<<table_bytes<<",\"disk_bytes\":"<<disk_bytes<<",\"peak_rss_bytes\":"<<peak_rss<<",\"resource_cap\":"<<(resourcecap?"true":"false")<<",\"meet\":"<<meet<<",\"key_labels\":"<<keylabels.size()<<",\"key_classes\":"<<keyclasses.size();
 arr("forward_depth",forward_depth,150);arr("backward_position",backward_position,150);arr("seed_position",seed_position,150);
 arr("seed_branch_positions",at_seed_position,200);arr("bound_naming_sizes",naming_size,N+1);arr("stage_nodes",stage_nodes,3);arr("by_depth",bydepth,min(total+1,PP));arr("branch_frontier",frontier,B+1);cout<<"}\n";
}
