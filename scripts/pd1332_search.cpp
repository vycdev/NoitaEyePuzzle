// Exact first-use prefix DFS for synthetic L1249 card puzzles.
#define main cr1327_unused_main
#include "cr1327_search.cpp"
#undef main
#include <cmath>
#include <set>
#include <sstream>

struct State {
 array<array<uint8_t,128>,9> deck{};
 array<int,9> head{};
 array<uint8_t,64> cg{},gc{};
 int pos=0; bool emitted=false;
 State(){cg.fill(255);gc.fill(255);for(int b=0;b<m;++b)for(int r=0;r<n;++r)deck[b][r]=deck[b][r+n]=r;}
};
void apply(State&s,const Move&p,int b){
 int h=(s.head[b]+1)%n;s.head[b]=h;uint8_t values[4];
 for(int k=0;k<p.k;++k)values[k]=s.deck[b][h+p.v[k]];
 for(int k=0;k<p.k;++k){int r=(h+p.s[k])%n;s.deck[b][r]=s.deck[b][r+n]=values[k];}
}
// Stop after naming the next emission whose move is not yet assigned.
// The move at an emission changes only subsequent emissions.
bool advance(State&s,const vector<Move>&moves,uint32_t assigned,int end=-1){
 if(end<0)end=events.size();
 while(s.pos<end){auto z=events[s.pos];
  if(!s.emitted){int c=s.deck[z.b][s.head[z.b]+rs[z.x]],y=z.y;
   if((s.cg[c]!=255&&s.cg[c]!=y)||(s.gc[y]!=255&&s.gc[y]!=c))return false;
   s.cg[c]=y;s.gc[y]=c;s.emitted=true;
  }
  if(!(assigned&(uint32_t(1)<<z.x)))return true;
  apply(s,moves[z.x],z.b);++s.pos;s.emitted=false;
 }return true;
}
uint32_t allbits(){return (uint32_t(1)<<a)-1;}
vector<int> firstuses(){vector<int>v(a,events.size());for(int i=0;i<int(events.size());++i)v[events[i].x]=min(v[events[i].x],i);return v;}
vector<int> ordered(vector<int>v){auto first=firstuses();stable_sort(v.begin(),v.end(),[&](int x,int y){return first[x]<first[y];});return v;}
void intlist(ostream&f,const vector<int>&v){f<<'[';for(int i=0;i<int(v.size());++i){if(i)f<<',';f<<v[i];}f<<']';}
struct Search {
 vector<Move> moves;vector<int> order;double cap;Clock::time_point start=Clock::now();
 uint64_t tried=0,solutions=0;vector<uint64_t> attempts,passed;
 vector<vector<int>> tuples;vector<Move>selected;bool capped=false,enumerate=false,true_first=false;
 double seconds(){return chrono::duration<double>(Clock::now()-start).count();}
 void dfs(int depth,const State&s,uint32_t assigned){
  if(capped||(!enumerate&&solutions))return;
  if(depth==int(order.size())){assert(s.pos==int(events.size()));++solutions;selected=moves;
   if(enumerate){vector<int>v;for(int j:order){auto it=find_if(cats[j].begin(),cats[j].end(),[&](const Move&p){return same(p,moves[j]);});assert(it!=cats[j].end());v.push_back(it-cats[j].begin());}tuples.push_back(v);}return;
  }
  int j=order[depth];
  Move original=moves[j];
  for(int ci=0;ci<int(cats[j].size())+(true_first?1:0);++ci){
   auto p=true_first?(ci==0?original:cats[j][ci-1]):cats[j][ci];
   if(true_first&&ci>0&&same(p,original))continue;
   if((tried&2047)==0&&seconds()>=cap){capped=true;return;}
   ++tried;++attempts[depth];moves[j]=p;State next=s;
   if(advance(next,moves,assigned|(uint32_t(1)<<j))){++passed[depth];dfs(depth+1,next,assigned|(uint32_t(1)<<j));}
   if(capped||(!enumerate&&solutions))return;
  }
 }
 void run(){attempts.resize(order.size());passed.resize(order.size());uint32_t assigned=allbits();for(int j:order)assigned&=~(uint32_t(1)<<j);State s;if(advance(s,moves,assigned))dfs(0,s,assigned);}
};
vector<int> parseletters(string s){replace(s.begin(),s.end(),',',' ');istringstream f(s);vector<int>out;int j;while(f>>j)out.push_back(j);return out;}
int main(int argc,char**argv){
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 assert(argc>=5);string mode=argv[1];load(argv[2]);auto truth=loadmoves(argv[3]);string output=argv[4];catalogue();
 if(mode=="tiny"){
  assert(n==7&&a==3);Search s;s.moves=truth;s.order=ordered({1,2});s.cap=240;s.enumerate=true;s.run();assert(!s.capped);
  vector<vector<int>>brute;uint64_t trials=0;
  for(int i=0;i<int(cats[1].size());++i)for(int j=0;j<int(cats[2].size());++j){auto moves=truth;moves[1]=cats[1][i];moves[2]=cats[2][j];++trials;
   if(evaluate(moves,0).conflicts==0){vector<int>t;for(int x:s.order)t.push_back(x==1?i:j);brute.push_back(t);}}
  sort(brute.begin(),brute.end());sort(s.tuples.begin(),s.tuples.end());assert(brute==s.tuples&&brute.size()==4);
  ofstream f(output);f<<"{\"status\":\"PASS\",\"brute_tuples\":"<<trials<<",\"zero_tuples\":"<<s.solutions<<",\"dfs_trials\":"<<s.tried<<",\"tuples\":[";
  for(int i=0;i<int(s.tuples.size());++i){if(i)f<<',';intlist(f,s.tuples[i]);}f<<"],\"seconds\":"<<s.seconds()<<'}';return 0;
 }
 if(mode=="true"){
  Search s;s.moves=truth;for(int j=1;j<a;++j)s.order.push_back(j);s.order=ordered(s.order);s.cap=60;s.true_first=true;s.run();
  assert(!s.capped&&s.solutions==1&&!evaluate(s.selected).conflicts);for(int j=0;j<a;++j)assert(same(s.selected[j],truth[j]));
  ofstream f(output);f<<"{\"status\":\"PASS\",\"emissions\":"<<events.size()<<",\"dfs_trials\":"<<s.tried<<",\"moves\":";movesjson(f,s.selected);f<<'}';return 0;
 }
 if(mode=="pilot"){
  assert(argc==7);rng.seed(stoull(argv[5]));int samples=stoi(argv[6]);auto first=firstuses();vector<int>used;
  for(int j=1;j<a;++j)if(first[j]<int(events.size()))used.push_back(j);used=ordered(used);
  auto begin=Clock::now();ofstream f(output);f.precision(17);f<<"{\"samples\":[";
  for(int i=0;i<samples;++i){int j=used[rng()%used.size()],ci;Move wrong;do{ci=rng()%cats[j].size();wrong=cats[j][ci];}while(same(wrong,truth[j]));auto moves=truth;moves[j]=wrong;State s;bool ok=advance(s,moves,allbits());auto e=evaluate(moves,0);assert(ok==(e.conflicts==0));assert(ok||s.pos==e.depth);
   if(i)f<<',';f<<"{\"letter\":"<<j<<",\"catalogue_index\":"<<ci<<",\"first_use\":"<<first[j]<<",\"conflict\":"<<(ok?-1:s.pos)<<",\"delay\":"<<(ok?-1:s.pos-first[j])<<'}';}
  f<<"],\"windows\":[";bool comma=false;
  // True-spine fanout at each row. Other rows stay true in this diagnostic.
  for(int j=1;j<a;++j){int next=events.size();for(int k:used)if(first[k]>first[j]){next=first[k];break;}
   State base;bool ok=advance(base,truth,allbits(),first[j]);assert(ok);
   uint64_t survivors=0,checked=0;auto start=Clock::now();
   for(const auto&p:cats[j]){State s=base;auto moves=truth;moves[j]=p;++checked;if(advance(s,moves,allbits(),min(int(events.size()),next+1)))++survivors;}
   double sec=chrono::duration<double>(Clock::now()-start).count();
   if(comma)f<<',';comma=true;f<<"{\"letter\":"<<j<<",\"first_use\":"<<first[j]<<",\"next_first_use\":"<<next<<",\"legal\":"<<checked<<",\"survivors\":"<<survivors<<",\"seconds\":"<<sec<<'}';
  }
  f<<"],\"seconds\":"<<chrono::duration<double>(Clock::now()-begin).count()<<'}';return 0;
 }
 if(mode=="estimate"){
  assert(argc==6);auto order=ordered(parseletters(argv[5]));auto first=firstuses();
  ofstream f(output);f.precision(17);f<<"{\"order\":";intlist(f,order);f<<",\"windows\":[";
  for(int depth=0;depth<int(order.size());++depth){int j=order[depth],end=depth+1<int(order.size())?min(int(events.size()),first[order[depth+1]]+1):events.size();State base;assert(advance(base,truth,allbits(),first[j]));uint64_t survivors=0;auto start=Clock::now();
   for(const auto&p:cats[j]){State s=base;auto moves=truth;moves[j]=p;if(advance(s,moves,allbits(),end))++survivors;}
   if(depth)f<<',';f<<"{\"letter\":"<<j<<",\"first_use\":"<<first[j]<<",\"end_exclusive\":"<<end<<",\"legal\":"<<cats[j].size()<<",\"survivors\":"<<survivors<<",\"seconds\":"<<chrono::duration<double>(Clock::now()-start).count()<<'}';
  }f<<"]}";return 0;
 }
 assert(mode=="search"&&argc==9);Search s;s.moves=truth;s.order=ordered(parseletters(argv[5]));s.cap=stod(argv[6]);rng.seed(stoull(argv[7]));if(stoi(argv[8]))shuffle(s.order.begin(),s.order.end(),rng);s.run();
 ofstream f(output);f.precision(17);f<<"{\"capped\":"<<(s.capped?"true":"false")<<",\"solutions\":"<<s.solutions<<",\"tried\":"<<s.tried<<",\"seconds\":"<<s.seconds()<<",\"order\":";intlist(f,s.order);f<<",\"attempts\":[";for(int i=0;i<int(s.attempts.size());++i){if(i)f<<',';f<<s.attempts[i];}f<<"],\"passed\":[";for(int i=0;i<int(s.passed.size());++i){if(i)f<<',';f<<s.passed[i];}f<<']';if(s.solutions){assert(!evaluate(s.selected).conflicts);f<<",\"moves\":";movesjson(f,s.selected);}f<<'}';return 0;
}
