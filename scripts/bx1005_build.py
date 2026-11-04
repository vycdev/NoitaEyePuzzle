"""Build owned bridge implementation from the hash-pinned middle engine."""
from bx1005_common import *
src=(ROOT/'scripts/mo1003_engine.cpp').read_text()
src=src.replace('#include <vector>','#include <vector>\n#include <string>\n#include <unordered_map>\n#include <sqlite3.h>\n#include <sys/resource.h>\n#include <filesystem>')
src=src.replace('int N,A,B,base,limit,enumerate_unused,fault,skip,anchor,begin_copy,end_copy;','int N,A,B,base,limit,enumerate_unused,fault,skip,anchor,begin_copy,end_copy;\nint meet; vector<array<int,3>> sparse; string spillpath;')
src=src.replace('void words(int k){',r'''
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
void words(int k){''')
start=src.index(' State s;s.q.fill(-1);s.owner.fill(-1);s.val.fill(-1);',src.index('void words'))
end=src.index('\n}',start)
src=src[:start]+''' run_bridge();if(!capped&&!limited)finished++;'''+src[end:]
src=src.replace('if(argc!=2)return 2;', 'if(argc<3||argc>4)return 2;spillpath=argv[2];if(argc==4)memory_limit=stoull(argv[3]);')
src=src.replace('if(!cin)return 8;init_cl();','int ns;cin>>meet>>ns;while(ns--){array<int,3>x;cin>>x[0]>>x[1]>>x[2];sparse.push_back(x);}\n if(meet<0||meet>begin_copy)return 9;\n if(!cin)return 8;init_cl();')
src=src.replace('arr("seed_branch_positions",at_seed_position,200);',r'''cout<<",\"forward_nodes\":"<<forward_nodes<<",\"backward_nodes\":"<<backward_nodes<<",\"forward_rows\":"<<forward_rows<<",\"backward_rows\":"<<backward_rows<<",\"probes\":"<<probes<<",\"hash_candidates\":"<<candidates<<",\"joins\":"<<joins<<",\"join_rejects\":"<<join_reject<<",\"spills\":"<<spills<<",\"estimated_table_bytes\":"<<table_bytes<<",\"disk_bytes\":"<<disk_bytes<<",\"peak_rss_bytes\":"<<peak_rss<<",\"resource_cap\":"<<(resourcecap?"true":"false")<<",\"meet\":"<<meet<<",\"key_labels\":"<<keylabels.size()<<",\"key_classes\":"<<keyclasses.size();
 arr("forward_depth",forward_depth,150);arr("backward_position",backward_position,150);arr("seed_position",seed_position,150);
 arr("seed_branch_positions",at_seed_position,200);''')
(ROOT/'scripts/bx1005_engine.cpp').write_text(src)
subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/bx1005_engine.cpp'),'-lsqlite3','-o',str(G/'bridge')],check=True)
write(R/'BUILD1005.json',dict(source_sha256=sha(ROOT/'scripts/bx1005_engine.cpp'),binary_sha256=sha(G/'bridge'),base_sha256=sha(ROOT/'scripts/mo1003_engine.cpp'),compiler='clang++ -O3 -std=c++17 -lsqlite3',memory_table_mib=64,sqlite_cache_mib=16,rss_ceiling_mib=384,disk_limit_gib=2))
clock('stage1_engine_built')
