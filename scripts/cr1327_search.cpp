// Exact names-free constraints for locally generated card puzzles.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>
#ifdef __APPLE__
#include <pthread.h>
#endif
using namespace std;
using Clock=chrono::steady_clock;
struct Move {int k=0; array<int,4> s{},v{};};
struct Event {int b,t,x,y;};
struct Obs {int b=-1,t=-1,x=-1,y=-1,c=-1;uint32_t mask=0;};
struct Eval {int conflicts=0,depth=0;Obs earlier,now;uint32_t culprits=0;};
int n,a,m;vector<int>rs;vector<vector<int>>ct,cr;vector<Event>events;
vector<vector<Move>>cats;
mt19937_64 rng;
Move sparse(const vector<int>&r){Move p;for(int i=0;i<n;++i)if(r[i]!=i){assert(p.k<4);p.s[p.k]=i;p.v[p.k++]=r[i];}return p;}
vector<int> dense(const Move&p){vector<int>r(n);iota(r.begin(),r.end(),0);for(int z=0;z<p.k;++z)r[p.s[z]]=p.v[z];return r;}
bool same(const Move&p,const Move&q){return p.k==q.k&&p.s==q.s&&p.v==q.v;}
bool rowlegal(const Move&p,int j){auto r=dense(p);for(int s:rs)if((r[s]+1)%n==rs[j])return false;return true;}
void catalogue(){cats.resize(a);Move id;
 for(int j=0;j<a;++j){auto add=[&](initializer_list<int>s,initializer_list<int>v){Move p;p.k=s.size();copy(s.begin(),s.end(),p.s.begin());copy(v.begin(),v.end(),p.v.begin());if(rowlegal(p,j))cats[j].push_back(p);};
 add({},{});if(!j)continue;
 for(int u=0;u<n;++u)for(int v=u+1;v<n;++v)for(int w=v+1;w<n;++w){
 add({u,v,w},{v,w,u});add({u,v,w},{w,u,v});
 for(int z=w+1;z<n;++z){add({u,v,w,z},{v,u,z,w});add({u,v,w,z},{w,z,u,v});add({u,v,w,z},{z,w,v,u});}}
 }}
void load(const string&path){ifstream f(path);f>>n>>a>>m;assert(n<=64&&a<=27&&m<=9);rs.resize(a);for(int&x:rs)f>>x;ct.resize(m);cr.resize(m);
 for(int b=0;b<m;++b){int l;f>>l;ct[b].resize(l);cr[b].resize(l);for(int&x:ct[b])f>>x;for(int&x:cr[b])f>>x;bool unknown=false;for(int x:cr[b]){if(x<0)unknown=true;else assert(!unknown);}}
 assert(f);events.clear();for(int t=0;;++t){bool any=false;for(int b=0;b<m;++b)if(t<int(cr[b].size())&&cr[b][t]>=0){events.push_back({b,t,cr[b][t],ct[b][t]});any=true;}if(!any)break;}}
vector<Move> loadmoves(const string&path){ifstream f(path);int x;for(int i=0;i<n;++i)f>>x;vector<Move>out;for(int j=0;j<a;++j){vector<int>r(n);for(int&v:r)f>>v;out.push_back(sparse(r));assert(rowlegal(out.back(),j));}assert(f);assert(out[0].k==0);return out;}
// Sparse cyclic storage is algebraically identical to deck'[r]=deck[(T[r]+1)%n].
// The count is the number of incompatible unordered pairs of supplied emissions.
Eval evaluate(const vector<Move>&moves,int cutoff=1000000000,bool witness=false){
 int deck[9][128],head[9]={},cardcount[64]={},glyphcount[64]={},pairs[64][64]={};
 uint32_t mask[9]={};vector<Obs>obs;if(witness)obs.reserve(events.size());
 for(int b=0;b<m;++b)for(int r=0;r<n;++r)deck[b][r]=deck[b][r+n]=r;
 Eval e;e.depth=events.size();int step=0;
 for(auto z:events){int b=z.b,h=head[b],c=deck[b][h+rs[z.x]],y=z.y;
  int delta=cardcount[c]+glyphcount[y]-2*pairs[c][y];
  if(delta&&e.depth==int(events.size())){e.depth=step;if(witness){e.now={b,z.t,z.x,y,c,mask[b]};for(auto it=obs.rbegin();it!=obs.rend();++it){auto old=*it;if((old.c==c&&old.y!=y)||(old.y==y&&old.c!=c)){e.earlier=old;break;}}e.culprits=e.now.mask|e.earlier.mask;}}
  e.conflicts+=delta;if(e.conflicts>cutoff)return e;
  ++cardcount[c];++glyphcount[y];++pairs[c][y];if(witness)obs.push_back({b,z.t,z.x,y,c,mask[b]});
  mask[b]|=uint32_t(1)<<z.x;h=(h+1==n?0:h+1);head[b]=h;
  const auto&p=moves[z.x];int values[4];for(int k=0;k<p.k;++k)values[k]=deck[b][h+p.v[k]];
  for(int k=0;k<p.k;++k){int r=h+p.s[k];if(r>=n)r-=n;deck[b][r]=deck[b][r+n]=values[k];}++step;
 }return e;
}
bool better(const Eval&x,const Eval&y){return x.conflicts<y.conflicts||(x.conflicts==y.conflicts&&x.depth>y.depth);}
void obsjson(ostream&f,const Obs&o){f<<"{\"body\":"<<o.b<<",\"clock\":"<<o.t<<",\"letter\":"<<o.x<<",\"glyph\":"<<o.y<<",\"origin_card\":"<<o.c<<",\"prefix_mask\":"<<o.mask<<'}';}
void evaljson(ostream&f,const Eval&e){f<<"{\"conflicts\":"<<e.conflicts<<",\"depth\":"<<e.depth<<",\"culprits\":[";bool first=true;for(int j=0;j<a;++j)if(e.culprits&(uint32_t(1)<<j)){if(!first)f<<',';first=false;f<<j;}f<<"],\"earlier\":";obsjson(f,e.earlier);f<<",\"event\":";obsjson(f,e.now);f<<'}';}
void movesjson(ostream&f,const vector<Move>&moves){f<<'[';for(int j=0;j<a;++j){if(j)f<<',';f<<'[';auto r=dense(moves[j]);for(int i=0;i<n;++i){if(i)f<<',';f<<r[i];}f<<']';}f<<']';}
int main(int argc,char**argv){
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 assert(argc>=5);auto start=Clock::now();auto elapsed=[&](){return chrono::duration<double>(Clock::now()-start).count();};
 string mode=argv[1];load(argv[2]);auto moves=loadmoves(argv[3]);string output=argv[4];
 if(mode=="check"){ofstream f(output);evaljson(f,evaluate(moves,1000000000,true));return 0;}
 catalogue();
 if(mode=="neighbourhood"){
  assert(evaluate(moves).conflicts==0);long long tried=1,zeros=1;vector<long long>per(a);vector<Move>example=moves;int changed=-1;
  for(int j=1;j<a;++j){Move old=moves[j];for(auto row:cats[j])if(!same(old,row)){moves[j]=row;++tried;if(!evaluate(moves,0).conflicts){++zeros;++per[j];if(changed<0){example=moves;changed=j;}}}moves[j]=old;}
  ofstream f(output);f<<"{\"tested\":"<<tried<<",\"zero_conflict_move_sets\":"<<zeros<<",\"seconds\":"<<elapsed()<<",\"per_letter\":[";for(int j=0;j<a;++j){if(j)f<<',';f<<per[j];}f<<"],\"example_changed_letter\":"<<changed<<",\"example_moves\":";movesjson(f,example);f<<'}';return 0;
 }
 assert(mode=="repair"&&argc==9);double cap=stod(argv[5]);rng.seed(stoull(argv[6]));bool uniform=stoi(argv[7]);int restart_seconds=stoi(argv[8]);
 auto current=evaluate(moves,1000000000,true),best=current;auto bestmoves=moves;long long evaluations=1,sweeps=0,accepted=0,kicks=0;vector<int>tabu(a,-100);int epoch=0;
 struct Point{double sec;int conflicts,depth,letter;};vector<Point>curve{{elapsed(),best.conflicts,best.depth,-1}};
 auto save=[&](){string tmp=output+".tmp";ofstream f(tmp);f.precision(17);f<<"{\"seconds\":"<<elapsed()<<",\"evaluations\":"<<evaluations<<",\"sweeps\":"<<sweeps<<",\"accepted\":"<<accepted<<",\"kicks\":"<<kicks<<",\"evaluation\":";evaljson(f,best);f<<",\"moves\":";movesjson(f,bestmoves);f<<",\"curve\":[";for(int i=0;i<int(curve.size());++i){if(i)f<<',';auto p=curve[i];f<<'['<<p.sec<<','<<p.conflicts<<','<<p.depth<<','<<p.letter<<']';}f<<"]}";f.close();rename(tmp.c_str(),output.c_str());};save();
 while(elapsed()<cap&&best.conflicts){
  vector<int>letters;uint32_t bits=uniform?((uint32_t(1)<<a)-1):current.culprits;
  for(int j=1;j<a;++j)if((bits&(uint32_t(1)<<j))&&int(sweeps)-tabu[j]>2)letters.push_back(j);
  if(letters.empty())for(int j=1;j<a;++j)if(bits&(uint32_t(1)<<j))letters.push_back(j);
  assert(!letters.empty());int j=letters[rng()%letters.size()];Move old=moves[j],chosen=old;Eval local=current;
  // Random catalogue offset removes deterministic preference for small supports.
  size_t off=rng()%cats[j].size();for(size_t k=0;k<cats[j].size();++k){if((k&1023)==0&&elapsed()>=cap)break;auto p=cats[j][(k+off)%cats[j].size()];if(same(p,old))continue;moves[j]=p;auto ne=evaluate(moves,local.conflicts);++evaluations;if(better(ne,local)){chosen=p;local=ne;if(!local.conflicts)break;}}
  moves[j]=chosen;++sweeps;tabu[j]=sweeps;
  if(better(local,current)){++accepted;current=evaluate(moves,1000000000,true);}else{moves[j]=old;}
  if(better(current,best)){best=current;bestmoves=moves;curve.push_back({elapsed(),best.conflicts,best.depth,j});save();}
  // Frozen 30-second restart: retain best, then perturb one eligible culprit row.
  if(int(elapsed()/restart_seconds)>epoch){epoch=int(elapsed()/restart_seconds);moves=bestmoves;current=best;vector<int>eligible;uint32_t bb=uniform?((uint32_t(1)<<a)-1):current.culprits;for(int q=1;q<a;++q)if(bb&(uint32_t(1)<<q))eligible.push_back(q);int q=eligible[rng()%eligible.size()];moves[q]=cats[q][rng()%cats[q].size()];current=evaluate(moves,1000000000,true);fill(tabu.begin(),tabu.end(),-100);++kicks;}
  save();
 }save();return 0;
}
