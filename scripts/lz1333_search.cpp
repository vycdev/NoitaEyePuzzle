// Lazy, exact move-entry search for synthetic L1249 card puzzles.
// T[r] is a pull source; deck'[r] = deck[(T[r]+1)%n].
#define main cr1327_unused_main
#include "cr1327_search.cpp"
#undef main
#include <set>
#include <sstream>

using Partial = array<int,64>;
uint64_t bank=0;
bool fits(const Move&p,const Partial&q,int j){
 uint64_t support=0;int preimage=(rs[j]+n-1)%n,u=preimage;
 for(int i=0;i<p.k;++i){int r=p.s[i];support|=uint64_t(1)<<r;
  if(q[r]>=0&&q[r]!=p.v[i])return false;
  if(p.v[i]==u)preimage=r;
 }
 if(bank&(uint64_t(1)<<preimage))return false;
 for(int r=0;r<n;++r)if(q[r]>=0&&q[r]!=r&&!(support&(uint64_t(1)<<r)))return false;
 return true;
}
// Independent of the full row catalogue: the only nontrivial legal supports
// are three vertices in a cycle, or four vertices in two disjoint swaps.
bool complete(const Partial&q,int j,Move&answer){
 uint64_t required=0,fixed=0,values=0;
 for(int r=0;r<n;++r)if(q[r]>=0){
  int v=q[r];if(v>=n||(values&(uint64_t(1)<<v)))return false;
  values|=uint64_t(1)<<v;
  if(r==v)fixed|=uint64_t(1)<<r;
  else required|=(uint64_t(1)<<r)|(uint64_t(1)<<v);
  if((bank&(uint64_t(1)<<r))&&(v+1)%n==rs[j])return false;
 }
 if(j==0){if(required)return false;answer=Move{};return rowlegal(answer,j);}
 int u=(rs[j]+n-1)%n;
 // The unique preimage of u must be outside the read bank.
 if(bank&(uint64_t(1)<<u))required|=uint64_t(1)<<u;
 if((required&fixed)||__builtin_popcountll(required)>4)return false;
 if(!required){answer=Move{};return true;}
 vector<int>base,extra;
 for(int r=0;r<n;++r){if(required&(uint64_t(1)<<r))base.push_back(r);else if(!(fixed&(uint64_t(1)<<r)))extra.push_back(r);}
 auto test=[&](vector<int>support){
  sort(support.begin(),support.end());int k=support.size();
  static const int p3[2][4]={{1,2,0,0},{2,0,1,0}};
  static const int p4[3][4]={{1,0,3,2},{2,3,0,1},{3,2,1,0}};
  for(int z=0;z<(k==3?2:3);++z){Move p;p.k=k;int preimage=u;bool good=true;
   for(int i=0;i<k;++i){p.s[i]=support[i];p.v[i]=support[k==3?p3[z][i]:p4[z][i]];
    if(q[p.s[i]]>=0&&q[p.s[i]]!=p.v[i]){good=false;break;}
    if(p.v[i]==u)preimage=p.s[i];
   }
   if(good&&!(bank&(uint64_t(1)<<preimage))){answer=p;return true;}
  }return false;
 };
 for(int size:{3,4}){
  int need=size-int(base.size());if(need<0||need>int(extra.size()))continue;
  auto go=[&](auto&&self,int start,int left)->bool{
   if(!left)return test(base);
   for(int i=start;i<=int(extra.size())-left;++i){base.push_back(extra[i]);bool ok=self(self,i+1,left-1);base.pop_back();if(ok)return true;}return false;
  };
  if(go(go,0,need))return true;
 }return false;
}
vector<int> letters(string s){replace(s.begin(),s.end(),',',' ');istringstream f(s);vector<int>out;int j;while(f>>j)out.push_back(j);return out;}
struct Lazy {
 vector<Partial> rows,inv;
 array<int,64>cg,gc;
 vector<Move>selected;
 vector<int>blank;
 set<vector<int>>tuples;
 uint64_t nodes=0,trials=0,trace_steps=0,conflicts=0,extend_reject=0,calls=0,solutions=0;
 int max_event=0,max_decisions=0;double cap=300,first_seconds=-1;
 bool capped=false,enumerate=false,random_order=false;
 Clock::time_point start=Clock::now();
 double seconds(){return chrono::duration<double>(Clock::now()-start).count();}
 Lazy(const vector<Move>&moves,const vector<int>&unknown):blank(unknown){
  rows.resize(a);inv.resize(a);cg.fill(-1);gc.fill(-1);
  for(int j=0;j<a;++j){rows[j].fill(-1);inv[j].fill(-1);auto d=dense(moves[j]);for(int r=0;r<n;++r){rows[j][r]=d[r];inv[j][d[r]]=r;}}
  for(int j:blank){assert(j>0&&j<a);rows[j].fill(-1);inv[j].fill(-1);}
 }
 bool stop(){if(!enumerate&&solutions)return true;if((calls&1023)==0&&seconds()>=cap)capped=true;return capped;}
 // Follow already decided entries only. Returning -1 means another entry is
 // needed; no card name is guessed to resolve it.
 int trace(int b,int t,int pos){for(;t>=0;--t){int j=cr[b][t],v=rows[j][pos];if(v<0)return -1;pos=(v+1)%n;}return pos;}
 void leaf(){
  ++solutions;if(first_seconds<0)first_seconds=seconds();selected.resize(a);
  for(int j=0;j<a;++j){assert(complete(rows[j],j,selected[j]));assert(fits(selected[j],rows[j],j));}
  assert(!evaluate(selected,0).conflicts);
  if(!enumerate)return;
  vector<int>tuple;
  auto expand=[&](auto&&self,int d)->void{
   if(d==int(blank.size())){assert(tuples.insert(tuple).second);return;}
   int j=blank[d];for(int z=0;z<int(cats[j].size());++z)if(fits(cats[j][z],rows[j],j)){tuple.push_back(z);self(self,d+1);tuple.pop_back();}
  };expand(expand,0);
 }
 void dfs(int e,int t,int pos,int decisions){
  ++calls;if(stop())return;max_event=max(max_event,e);max_decisions=max(max_decisions,decisions);
  if(e==int(events.size())){leaf();return;}
  auto z=events[e];
  for(;t>=0;--t){++trace_steps;int j=cr[z.b][t],v=rows[j][pos];
   if(v>=0){pos=(v+1)%n;continue;}
   struct Value{int v,rank;};vector<Value>values;
   for(int w=0;w<n;++w){if(inv[j][w]>=0)continue;++trials;rows[j][pos]=w;Move completion;
    if(complete(rows[j],j,completion)){
     int c=trace(z.b,t-1,(w+1)%n);
     if(c>=0&&((cg[c]>=0&&cg[c]!=z.y)||(gc[z.y]>=0&&gc[z.y]!=c))){++conflicts;}
     else values.push_back({w,c>=0&&cg[c]==z.y?0:(w==pos?1:2)});
    }else ++extend_reject;
    rows[j][pos]=-1;
   }
   if(random_order)shuffle(values.begin(),values.end(),rng);
   else stable_sort(values.begin(),values.end(),[](Value x,Value y){return x.rank<y.rank;});
   for(auto choice:values){++nodes;rows[j][pos]=choice.v;inv[j][choice.v]=pos;
    dfs(e,t-1,(choice.v+1)%n,decisions+1);
    rows[j][pos]=-1;inv[j][choice.v]=-1;
    if(capped||(!enumerate&&solutions))return;
   }return;
  }
  if((cg[pos]>=0&&cg[pos]!=z.y)||(gc[z.y]>=0&&gc[z.y]!=pos)){++conflicts;return;}
  bool fresh=cg[pos]<0;if(fresh){assert(gc[z.y]<0);cg[pos]=z.y;gc[z.y]=pos;}
  if(e+1==int(events.size()))dfs(e+1,-1,0,decisions);
  else{auto next=events[e+1];dfs(e+1,next.t-1,rs[next.x],decisions);}
  if(fresh){cg[pos]=-1;gc[z.y]=-1;}
 }
 void run(){if(events.empty())leaf();else{auto z=events[0];dfs(0,z.t-1,rs[z.x],0);}}
};
void validate_partial(const vector<Move>&truth,int count,const string&out){
 catalogue();rng.seed(1333000+n);int sat=0,unsat=0;uint64_t checked=0;
 for(int test=0;test<count;++test){int j=test%a;Partial q;q.fill(-1);
  auto d=dense(cats[j][rng()%cats[j].size()]);int known=rng()%(n+1);
  vector<int>positions(n);iota(positions.begin(),positions.end(),0);shuffle(positions.begin(),positions.end(),rng);
  for(int i=0;i<known;++i)q[positions[i]]=d[positions[i]];
  if(test%3){int mutations=1+rng()%3;for(int k=0;k<mutations;++k)q[rng()%n]=rng()%n;}
  Move got;bool actual=complete(q,j,got),expected=false;
  for(const auto&p:cats[j]){++checked;if(fits(p,q,j)){expected=true;break;}}
  assert(actual==expected);if(actual){assert(fits(got,q,j));++sat;}else ++unsat;
 }
 ofstream f(out);f<<"{\"status\":\"PASS\",\"cards\":"<<n<<",\"random_partials\":"<<count<<",\"extendable\":"<<sat<<",\"inconsistent\":"<<unsat<<",\"enumerated_rows_checked\":"<<checked<<'}';
}
int main(int argc,char**argv){
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 assert(argc>=5);string mode=argv[1];load(argv[2]);auto moves=loadmoves(argv[3]);string output=argv[4];
 for(int r:rs)bank|=uint64_t(1)<<r;
 if(mode=="extend"){assert(argc==6);validate_partial(moves,stoi(argv[5]),output);return 0;}
 if(mode=="tiny"){
  catalogue();Lazy s(moves,{1,2});s.enumerate=true;s.cap=240;s.run();assert(!s.capped);
  set<vector<int>>expected;uint64_t total=0;
  for(int i=0;i<int(cats[1].size());++i)for(int j=0;j<int(cats[2].size());++j){auto candidate=moves;candidate[1]=cats[1][i];candidate[2]=cats[2][j];++total;if(!evaluate(candidate,0).conflicts)expected.insert({i,j});}
  assert(expected==s.tuples&&expected.size()==4&&total==17161);
  ofstream f(output);f<<"{\"status\":\"PASS\",\"feasible_tuples\":"<<expected.size()<<",\"total_tuples\":"<<total<<",\"partial_leaves\":"<<s.solutions<<",\"nodes\":"<<s.nodes<<",\"seconds\":"<<s.seconds()<<",\"tuples\":[";
  bool comma=false;for(auto v:expected){if(comma)f<<',';comma=true;f<<'['<<v[0]<<','<<v[1]<<']';}f<<"]}";return 0;
 }
 assert(mode=="search"&&argc==9);auto unknown=letters(argv[5]);Lazy s(moves,unknown);s.cap=stod(argv[6]);rng.seed(stoull(argv[7]));s.random_order=stoi(argv[8]);s.run();
 ofstream f(output);f.precision(17);
 f<<"{\"capped\":"<<(s.capped?"true":"false")<<",\"solutions\":"<<s.solutions<<",\"nodes\":"<<s.nodes<<",\"value_trials\":"<<s.trials<<",\"calls\":"<<s.calls<<",\"trace_steps\":"<<s.trace_steps<<",\"naming_rejects\":"<<s.conflicts<<",\"extendability_rejects\":"<<s.extend_reject<<",\"max_event\":"<<s.max_event<<",\"max_decisions\":"<<s.max_decisions<<",\"seconds\":"<<s.seconds()<<",\"first_seconds\":"<<s.first_seconds;
 if(s.solutions){f<<",\"emissions\":"<<events.size()<<",\"moves\":";movesjson(f,s.selected);}f<<'}';
}
