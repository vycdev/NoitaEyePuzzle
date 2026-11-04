// Exact set-valued tolerant opening counter for the Noita puzzle.
// A diagram is a union of raw positional tuples, never a count of correction witnesses.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <functional>
#include <iostream>
#include <map>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using namespace std;
struct Big {array<uint32_t,8>a{};Big(unsigned x=0){a[0]=x;} Big& operator+=(const Big& b){uint64_t c=0;for(int i=0;i<8;i++){c+=uint64_t(a[i])+b.a[i];a[i]=c%1000000000;c/=1000000000;}if(c)throw runtime_error("BIG_OVERFLOW");return *this;} string str()const{int i=7;while(i&&!a[i])i--;string s=to_string(a[i]);while(i--){string t=to_string(a[i]);s+=string(9-t.size(),'0')+t;}return s;}};
struct Node {int v;vector<pair<int,int>> es;};
struct PairHash {size_t operator()(const pair<int,int>&p)const{return (uint64_t(uint32_t(p.first))<<32)^uint32_t(p.second);}};
struct DD {
 vector<Node> ns{{99,{}},{99,{}}}; unordered_map<size_t,vector<int>> intern;
 unordered_map<pair<int,int>,int,PairHash> uc,pc,dc;size_t edges=0,ops=0,live=2,gc_trigger=10000000;vector<int> keep;string phase="start";
 chrono::steady_clock::time_point start=chrono::steady_clock::now();double cap=300;
 void check(){if((++ops%8192)==0){if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>cap)throw runtime_error("COUNTER_TIME_CAP");if(live>1500000||edges>80000000)throw runtime_error("COUNTER_MEMORY_GUARD_"+phase+"_nodes"+to_string(live)+"_edges"+to_string(edges));}}
 int make(int v,vector<pair<int,int>> es){check();es.erase(remove_if(es.begin(),es.end(),[](auto p){return !p.second;}),es.end());if(es.empty())return 0;sort(es.begin(),es.end());
  size_t h=v+12345;for(auto [x,y]:es){h^=(uint64_t(x+1)*1000000007ULL+y+0x9e3779b9ULL)+(h<<6)+(h>>2);}auto &bucket=intern[h];for(int n:bucket)if(ns[n].v==v&&ns[n].es==es)return n;
  int n=ns.size();live++;edges+=es.size();ns.push_back({v,move(es)});bucket.push_back(n);return n;}
 int leaf(int v,const vector<int>&xs){vector<pair<int,int>>es;for(int x:xs)es.push_back({x,1});return make(v,move(es));}
 int uni(int a,int b){check();if(!a||a==b)return b;if(!b)return a;if(a>b)swap(a,b);auto key=make_pair(a,b);auto it=uc.find(key);if(it!=uc.end())return it->second;if(a==1||b==1||ns[a].v!=ns[b].v)throw runtime_error("UNION_SUPPORT");
  auto x=ns[a].es,y=ns[b].es;vector<pair<int,int>>es;size_t i=0,j=0;while(i<x.size()||j<y.size()){if(j==y.size()||(i<x.size()&&x[i].first<y[j].first))es.push_back(x[i++]);else if(i==x.size()||y[j].first<x[i].first)es.push_back(y[j++]);else{es.push_back({x[i].first,uni(x[i].second,y[j].second)});i++;j++;}}int n=make(ns[a].v,move(es));uc[key]=n;return n;}
 int prod(int a,int b){check();if(!a||!b)return 0;if(a==1)return b;if(b==1)return a;if(a>b)swap(a,b);auto key=make_pair(a,b);auto it=pc.find(key);if(it!=pc.end())return it->second;
  int av=ns[a].v,bv=ns[b].v;if(av==bv)throw runtime_error("PRODUCT_OVERLAP");if(av>bv)swap(a,b);auto x=ns[a].es;vector<pair<int,int>>es;for(auto [v,c]:x)es.push_back({v,prod(c,b)});int n=make(ns[a].v,move(es));pc[key]=n;return n;}
 int diff(int a,int b){check();if(!a||a==b)return 0;if(!b)return a;if(a==1||b==1||ns[a].v!=ns[b].v)throw runtime_error("DIFF_SUPPORT");auto key=make_pair(a,b);auto it=dc.find(key);if(it!=dc.end())return it->second;auto x=ns[a].es,y=ns[b].es;vector<pair<int,int>>es;size_t j=0;for(auto [v,c]:x){while(j<y.size()&&y[j].first<v)j++;es.push_back({v,diff(c,j<y.size()&&y[j].first==v?y[j].second:0)});}int n=make(ns[a].v,move(es));dc[key]=n;return n;}

 void gc(){vector<unsigned char>mark(ns.size());mark[0]=mark[1]=1;function<void(int)>visit=[&](int n){if(mark[n])return;mark[n]=1;for(auto [r,ch]:ns[n].es)visit(ch);};for(int n:keep)if(n)visit(n);intern.clear();uc.clear();pc.clear();dc.clear();live=2;edges=0;
  for(int n=2;n<(int)ns.size();n++){if(!mark[n]){vector<pair<int,int>>().swap(ns[n].es);ns[n].v=-1;continue;}live++;edges+=ns[n].es.size();size_t h=ns[n].v+12345;for(auto [x,y]:ns[n].es)h^=(uint64_t(x+1)*1000000007ULL+y+0x9e3779b9ULL)+(h<<6)+(h>>2);intern[h].push_back(n);}
 }
 Big count(int root){unordered_map<int,Big>memo;function<Big(int)>go=[&](int n){if(n<2)return Big(n);auto it=memo.find(n);if(it!=memo.end())return it->second;Big c;for(auto [v,ch]:ns[n].es)c+=go(ch);memo[n]=c;return c;};return go(root);}
};
struct Row {int line,section;string raw,s;};
struct Trie {struct N{array<int,30> c;int end=-1;N(){c.fill(-1);}};vector<N>ns{N()};vector<string>ss;int K;
 Trie(vector<string>s,int k):ss(move(s)),K(k){for(int j=0;j<(int)ss.size();j++){int n=0;for(unsigned char c:ss[j]){int a=c-'a';if(ns[n].c[a]<0){ns[n].c[a]=ns.size();ns.emplace_back();}n=ns[n].c[a];}ns[n].end=j;}}
 void near(const string&s,int e,const function<void(int,int)>&cb)const{function<void(int,int,int)>go=[&](int n,int pos,int used){if(pos==(int)s.size()){if(ns[n].end>=0)cb(ns[n].end,used);return;}int a=s[pos]-'a';if(ns[n].c[a]>=0)go(ns[n].c[a],pos+1,used);if(used<e)for(int b=0;b<K;b++)if(b!=a&&ns[n].c[b]>=0)go(ns[n].c[b],pos+1,used+1);};go(0,0,0);}
};
using Table=map<string,int>;
struct Counter {
 DD d;vector<Row>rows;int A,K,e,orth;array<int,30>cls{},capacity{};vector<int>shape{30,30,30,6,11,6,25,25,25};
 void setup(){for(int i=0;i<A;i++)cls[i]=i;vector<vector<int>>groups={{21,22},{2,10}};if(A==30){groups.push_back({0,26,28});groups.push_back({14,27});}if(orth)for(auto g:groups)for(int x:g)cls[x]=g[0];map<int,int>remap;for(int i=0;i<A;i++){if(!remap.count(cls[i])){int v=remap.size();remap[cls[i]]=v;}cls[i]=remap[cls[i]];}K=remap.size();for(int i=0;i<A;i++)capacity[cls[i]]++;
  for(auto &r:rows){r.s=r.raw;for(char &c:r.s)c='a'+cls[c-'a'];}}
 vector<int>eligible(int role){vector<int>v;for(int i=0;i<(int)rows.size();i++)if((int)rows[i].s.size()>=shape[role])v.push_back(i);return v;}
 int triple_relation(const map<int,vector<int>>&buckets,int first){
  vector<pair<int,vector<int>>>bs(buckets.begin(),buckets.end());vector<pair<int,int>>top;
  for(auto &[a,aa]:bs){vector<pair<int,int>>mid;for(auto &[b,bb]:bs){vector<int>last;for(auto &[c,cc]:bs){map<int,int>cnt;for(int x:{a,b,c})if(x>=0)cnt[x]++;bool ok=true;for(auto [x,n]:cnt)if(n>capacity[x])ok=false;if(ok)last.insert(last.end(),cc.begin(),cc.end());}sort(last.begin(),last.end());last.erase(unique(last.begin(),last.end()),last.end());int z=d.leaf(first+2,last);if(z)for(int x:bb)mid.push_back({x,z});}int m=d.make(first+1,move(mid));if(m)for(int x:aa)top.push_back({x,m});}return d.make(first,move(top));}
 Table triple(int depth,int parentlength,int first){
  map<string,vector<int>>groups;for(int i:eligible(first))groups[rows[i].s.substr(0,depth)].push_back(i);vector<string>ss;vector<vector<int>>members;for(auto &[s,v]:groups){ss.push_back(s);members.push_back(v);}Trie trie(ss,K);Table out;map<string,vector<int>> pending;size_t saved_keep=d.keep.size();unordered_set<string>seen;
  auto process=[&](const string&p){d.check();if(!seen.insert(p).second)return;map<int,vector<int>>buckets;trie.near(p,e,[&](int j,int dist){for(int r:members[j])buckets[(e>dist)?-1:(rows[r].s[depth]-'a')].push_back(r);});if(buckets.empty())return;int rel=triple_relation(buckets,first);if(rel){string key=p.substr(0,parentlength);pending[key].push_back(rel);d.keep.push_back(rel);}if(d.edges>d.gc_trigger)d.gc();};
  for(int i=0;i<(int)ss.size();i++){
   const string&s=ss[i];process(s);if(!e)continue;
   // A common-prefix correction not equal to any input prefix either lies in
   // the intersection of two radius-one balls, or all raw prefixes agree.
   // In the latter case changes beyond the returned ancestor prefix are
   // dominated by the unchanged common prefix (strictly more error budget).
   set<int> forkclasses;int choices=0;for(int r:members[i])forkclasses.insert(rows[r].s[depth]-'a');for(int c:forkclasses)choices+=capacity[c];
   if(choices>=3)for(int p=0;p<min(depth,parentlength);p++)for(int c=0;c<K;c++)if(c!=s[p]-'a'){string q=s;q[p]='a'+c;process(q);}
   trie.near(s,2,[&](int j,int dist){if(j<=i||!dist)return;vector<int>diff;for(int p=0;p<depth;p++)if(s[p]!=ss[j][p])diff.push_back(p);if(dist==1){int p=diff[0];if(p<parentlength)for(int c=0;c<K;c++){string q=s;q[p]='a'+c;process(q);}}else for(int p:diff){string q=s;q[p]=ss[j][p];process(q);}});
  }
  for(auto &[key,rs]:pending){while(rs.size()>1){vector<int> next;for(size_t i=0;i<rs.size();i+=2)next.push_back(i+1<rs.size()?d.uni(rs[i],rs[i+1]):rs[i]);rs=move(next);}out[key]=rs[0];d.keep.push_back(rs[0]);if(d.edges>d.gc_trigger)d.gc();}d.keep.resize(saved_keep);for(auto &[k,n]:out)d.keep.push_back(n);d.gc();return out;
 }
 Table leaf_for(int role,int length,const Table&other){set<string>prefixes;for(auto &[s,n]:other)prefixes.insert(s.substr(0,length-1));map<string,vector<int>>groups;for(int r:eligible(role))groups[rows[r].s.substr(0,length)].push_back(r);vector<string>ss;vector<vector<int>>members;for(auto &[s,v]:groups){ss.push_back(s);members.push_back(v);}Trie trie(ss,K);Table out;
  for(auto p:prefixes)for(int c=0;c<K;c++){string s=p+char('a'+c);vector<int>ids;trie.near(s,e,[&](int j,int dist){ids.insert(ids.end(),members[j].begin(),members[j].end());});if(ids.empty())continue;sort(ids.begin(),ids.end());ids.erase(unique(ids.begin(),ids.end()),ids.end());out[s]=d.leaf(role,ids);d.keep.push_back(out[s]);if(d.edges>d.gc_trigger)d.gc();}return out;}
 Table join(vector<Table> ts,int depth,int parentlength){vector<map<string,vector<pair<int,int>>>>gs;for(auto&t:ts){map<string,vector<pair<int,int>>>g;for(auto &[s,n]:t)g[s.substr(0,depth)].push_back({s[depth]-'a',n});gs.push_back(move(g));}Table out;map<string,size_t> slots;
  for(auto &[p,v]:gs[0]){bool all=true;for(size_t i=1;i<gs.size();i++)if(!gs[i].count(p))all=false;if(!all)continue;array<int,30>used{};function<void(int,int)>go=[&](int i,int rel){d.check();if(i==(int)gs.size()){string key=p.substr(0,parentlength);out[key]=d.uni(out[key],rel);return;}for(auto [c,n]:gs[i][p])if(used[c]<capacity[c]){used[c]++;go(i+1,d.prod(rel,n));used[c]--;}};go(0,1);string key=p.substr(0,parentlength);if(!slots.count(key)){slots[key]=d.keep.size();d.keep.push_back(out[key]);}else d.keep[slots[key]]=out[key];if(d.edges>d.gc_trigger)d.gc();}return out;}
 void retain(initializer_list<const Table*>tables){d.keep.clear();for(auto t:tables)for(auto &[k,n]:*t)d.keep.push_back(n);d.gc();}
 int build(){if(shape.size()==3){auto t=triple(1,0,0);return t.count("")?t[""]:0;}d.phase="left24";auto left=triple(24,3,0);d.phase="right20";auto right20=triple(20,10,6);if(left.empty()||right20.empty())return 0;d.phase="leaf4";auto leaf4=leaf_for(4,10,right20);d.phase="join9";auto right9=join({leaf4,right20},9,6);right20.clear();leaf4.clear();retain({&left,&right9});d.phase="leaf35";auto leaf3=leaf_for(3,6,right9),leaf5=leaf_for(5,6,right9);d.phase="join5";auto right5=join({leaf3,leaf5,right9},5,3);right9.clear();leaf3.clear();leaf5.clear();retain({&left,&right5});d.phase="root2";auto root=join({left,right5},2,0);left.clear();right5.clear();retain({&root});return root.count("")?root[""]:0;}

 int restrict_same(int root,bool ascending){map<pair<int,int>,int>memo;function<int(int,int)>go=[&](int n,int state){if(n<2)return n;auto key=make_pair(n,state);auto it=memo.find(key);if(it!=memo.end())return it->second;auto es=d.ns[n].es;vector<pair<int,int>>out;for(auto [r,ch]:es){if(state>=0){if(ascending){if(rows[r].line<=rows[state].line||rows[r].section!=rows[state].section)continue;}else if(rows[r].section!=state)continue;}out.push_back({r,go(ch,ascending?r:(state<0?rows[r].section:state))});}int z=d.make(d.ns[n].v,move(out));memo[key]=z;return z;};return go(root,-1);}
 int remap_strings(int root){vector<map<string,int>>ids(shape.size());for(int v=0;v<(int)shape.size();v++)for(auto&r:rows){string s=r.raw.substr(0,shape[v]);if(!ids[v].count(s)){int n=ids[v].size();ids[v][s]=n;}}unordered_map<int,int>memo;function<int(int)>go=[&](int n){if(n<2)return n;if(memo.count(n))return memo[n];int v=d.ns[n].v;auto es=d.ns[n].es;map<int,int>out;for(auto [r,ch]:es){int s=ids[v][rows[r].raw.substr(0,shape[v])];out[s]=d.uni(out[s],go(ch));}vector<pair<int,int>>ee(out.begin(),out.end());return memo[n]=d.make(v,move(ee));};return go(root);}
 void emit(int root,int tier,int limit,ostream&fo,set<vector<string>>&seen){vector<int>chosen(shape.size(),-1);int emitted=0;function<void(int)>go=[&](int n){d.check();if(!n||emitted>=limit)return;if(n==1){vector<string>ss;for(int v=0;v<(int)shape.size();v++)ss.push_back(rows[chosen[v]].raw.substr(0,shape[v]));if(!seen.insert(ss).second)return;fo<<"{\"tier\":\""<<char('A'+tier)<<"\",\"rows\":[";for(int v=0;v<(int)shape.size();v++)fo<<(v?",":"")<<chosen[v];fo<<"]}\n";emitted++;return;}int v=d.ns[n].v;auto es=d.ns[n].es;set<pair<string,int>>visited;for(auto [r,ch]:es){if(!visited.insert({rows[r].raw.substr(0,shape[v]),ch}).second)continue;chosen[v]=r;go(ch);if(emitted>=limit)break;}};go(root);}
};
int main(int argc,char**argv){try{if(argc<4)throw runtime_error("usage input output-prefix cap");ifstream fi(argv[1]);int N;Counter c;if(getenv("TT1015_GC_TRIGGER"))c.d.gc_trigger=stoull(getenv("TT1015_GC_TRIGGER"));fi>>N>>c.A>>c.e>>c.orth;c.d.cap=stod(argv[3]);for(int i=0;i<N;i++){Row r;fi>>r.line>>r.section>>r.raw;c.rows.push_back(r);}if(!fi)throw runtime_error("INPUT_FORMAT");c.setup();if(argc>4){string flag=argv[4];if(flag.rfind("toy",0)==0)c.shape={3,3,3};if(flag=="faultFork")for(int i=0;i<c.K;i++)c.capacity[i]=c.A;if(flag=="faultBudget")c.e=2;if(flag=="faultOrth"){c.K=1;c.capacity[0]=c.A;for(auto&r:c.rows)r.s=string(r.s.size(),'a');}}int root=c.build();c.d.phase="same_passage";int same=c.restrict_same(root,false);c.d.keep.push_back(same);c.d.gc();c.d.phase="increasing_positions";int asc=c.restrict_same(root,true);c.d.keep.push_back(asc);c.d.gc();c.d.phase="tier_difference";int b=c.d.diff(same,asc),cc=c.d.diff(root,same);c.d.keep.push_back(b);c.d.keep.push_back(cc);c.d.gc();c.d.phase="distinct_strings";int distinct=c.remap_strings(root);bool target=false;if(argc>4&&string(argv[4])=="target"){int n=root;for(int v=0;v<9&&n>1;v++){auto es=c.d.ns[n].es;auto it=find_if(es.begin(),es.end(),[&](auto p){return p.first==v;});n=it==es.end()?0:it->second;}target=n==1;}ofstream out(string(argv[2])+".json");out<<"{\"status\":\"COMPLETE\",\"A\":\""<<c.d.count(asc).str()<<"\",\"B\":\""<<c.d.count(b).str()<<"\",\"C\":\""<<c.d.count(cc).str()<<"\",\"total\":\""<<c.d.count(root).str()<<"\",\"distinct\":\""<<c.d.count(distinct).str()<<"\",\"nodes\":"<<c.d.ns.size()<<",\"target_member\":"<<(target?"true":"false")<<",\"edges\":"<<c.d.edges<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-c.d.start).count()<<"}\n";ofstream fo(string(argv[2])+".entries.jsonl");if(argc>4&&(string(argv[4])=="all"||string(argv[4])=="toyAll")){vector<int> path(c.shape.size());function<void(int)> dump=[&](int n){if(!n)return;if(n==1){fo<<"[";for(int v=0;v<(int)c.shape.size();v++)fo<<(v?",":"")<<path[v];fo<<"]\n";return;}for(auto [r,ch]:c.d.ns[n].es){path[c.d.ns[n].v]=r;dump(ch);}};dump(root);return 0;}set<vector<string>>seen;c.emit(asc,0,1000,fo,seen);c.emit(b,1,1000,fo,seen);c.emit(cc,2,1000,fo,seen);cerr<<"COMPLETE nodes="<<c.d.ns.size()<<" edges="<<c.d.edges<<"\n";return 0;}catch(exception&e){if(argc>2){ofstream out(string(argv[2])+".json");out<<"{\"status\":\"INCOMPLETE\",\"reason\":\""<<e.what()<<"\"}\n";}cerr<<e.what()<<"\n";return 2;}}
