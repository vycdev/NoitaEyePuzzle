// Exact first-hit discovery for the synthetic shared-shuffle card puzzle.
// Input/output is a deliberately small numeric protocol, driven by sf1253_run.py.
#include <algorithm>
#include <chrono>
#include <fstream>
#include <iostream>
#include <set>
#include <tuple>
#include <vector>
using namespace std;
struct Equation {vector<int> word; int x,y,b,t;};
struct Event {int a,x,y;};
struct Engine {
 int n,a,s; bool enumerate=false, capped=false; double cap;
 vector<int>B; vector<vector<int>>fixed,used,completed;
 vector<Equation>eq; vector<pair<int,int>>trail;
 vector<vector<vector<int>>>solutions;
 long long nodes=0,contradictions=0,attempts=0,rejected=0,paths=0,steps=0;
 long long single_hit_first=0; int maxdepth=0,bestprefix=0, deepest_t=0;
 vector<long long>at_depth,fail_t;
 chrono::steady_clock::time_point start=chrono::steady_clock::now();
 double elapsed(){return chrono::duration<double>(chrono::steady_clock::now()-start).count();}
 bool assign(int z,int x,int y){
  if(fixed[z][x]>=0)return fixed[z][x]==y;
  if(used[z][y]>=0)return false;
  if(x!=y){
   if(fixed[z][y]==y || used[z][x]==x)return false;
   int count=0;
   for(int i=0;i<n;i++){
    bool moved=(fixed[z][i]>=0&&fixed[z][i]!=i)||(used[z][i]>=0&&used[z][i]!=i)||i==x||i==y;
    count+=moved;
   }
   if(count>(z==a?n:s))return false;
  } else if ((used[z][x]>=0&&used[z][x]!=x))return false;
  fixed[z][x]=y;used[z][y]=x;trail.push_back({z,x});return true;
 }
 void undo(size_t mark){while(trail.size()>mark){auto[z,x]=trail.back();trail.pop_back();used[z][fixed[z][x]]=-1;fixed[z][x]=-1;}}
 bool complete(){
  completed=fixed;
  for(int z=0;z<=a;z++)for(int x=0;x<n;x++)if(fixed[z][x]<0){
   // Close each assigned directed chain; untouched sites stay fixed.
   int root=x;
   for(int k=0;used[z][root]>=0;k++){
    if(k>=n)return false;
    root=used[z][root];
   }
   completed[z][x]=root;
  }
  return true;
 }
 int evaluate(const Equation&e){int v=e.x;for(int z:e.word){v=completed[a][completed[z][v]];steps++;}return v;}
 void dfs(int depth){
  if(capped || (!enumerate&&!solutions.empty()))return;
  if(elapsed()>=cap){capped=true;return;}
  nodes++;maxdepth=max(maxdepth,depth);
  if((int)at_depth.size()<=depth)at_depth.resize(depth+1);at_depth[depth]++;
  if(!complete()){rejected++;return;}
  int bad=-1;
  for(int i=0;i<(int)eq.size();i++){paths++;if(evaluate(eq[i])!=eq[i].y){bad=i;break;}}
  bestprefix=max(bestprefix,bad<0?(int)eq.size():bad);
  if(bad<0){
   if(!enumerate){solutions.push_back(completed);return;}
   // Exact enumeration mode completes every free row before recording a key.
   int z=-1,x=-1;
   for(int j=0;j<=a&&z<0;j++)for(int i=0;i<n;i++)if(fixed[j][i]<0){z=j;x=i;break;}
   if(z<0){solutions.push_back(completed);return;}
   size_t mark=trail.size();
   for(int y=0;y<n;y++){attempts++;if(assign(z,x,y))dfs(depth+1);else rejected++;undo(mark);if(capped)return;}
   return;
  }
  contradictions++;auto&e=eq[bad];deepest_t=max(deepest_t,e.t);
  if((int)fail_t.size()<=e.t)fail_t.resize(e.t+1);fail_t[e.t]++;
  vector<Event>events;set<pair<int,int>>seen;int v=e.x;
  for(int z:e.word){
   if(fixed[z][v]<0&&seen.insert({z,v}).second)events.push_back({z,v,completed[z][v]});
   v=completed[z][v];
   if(fixed[a][v]<0&&seen.insert({a,v}).second)events.push_back({a,v,completed[a][v]});
   v=completed[a][v];
  }
  // Partition all legal completions by the FIRST changed row on this path.
  // In particular, do not presume a letter occurs only once in the equation.
  size_t outer=trail.size();
  for(auto ev:events){
   size_t mark=trail.size();vector<pair<int,int>>order;
   for(int y=0;y<n;y++)if(y!=ev.y){
    if(assign(ev.a,ev.x,y)){
     complete();int hits=(evaluate(e)==e.y);order.push_back({-hits,y});undo(mark);
    }
   }
   sort(order.begin(),order.end());
   for(auto rank:order){
    int y=rank.second;attempts++;if(rank.first<0)single_hit_first++;
    if(assign(ev.a,ev.x,y))dfs(depth+1);else rejected++;
    undo(mark);
    if(capped||(!enumerate&&!solutions.empty())){undo(outer);return;}
   }
   // The next branch must agree at this earlier event.
   if(!assign(ev.a,ev.x,ev.y))break;
  }
  undo(outer);
 }
};
int main(int argc,char**argv){
 if(argc!=3)return 2;ifstream f(argv[1]);ofstream o(argv[2]);Engine e;
 int count,enumerate;f>>e.n>>e.a>>e.s>>e.cap>>enumerate>>count;e.enumerate=enumerate;
 e.B.resize(e.n);for(auto&v:e.B)f>>v;
 e.fixed.assign(e.a+1,vector<int>(e.n,-1));e.used=e.fixed;
 for(int x=0;x<e.n;x++)if(e.B[x]>=0&&!e.assign(e.a,x,e.B[x]))return 3;
 for(int z=0;z<e.a;z++)for(int x=0;x<e.n;x++){int y;f>>y;if(y>=0&&!e.assign(z,x,y))return 3;}
 for(int i=0;i<count;i++){Equation q;int len;f>>len>>q.x>>q.y>>q.b>>q.t;q.word.resize(len);for(int&z:q.word)f>>z;e.eq.push_back(q);}
 if(!f)return 4;e.dfs(0);
 o<<"{\"status\":\""<<(e.capped?"CAPPED":e.solutions.empty()?"UNSAT":"SAT")<<"\",\"seconds\":"<<e.elapsed()
  <<",\"nodes\":"<<e.nodes<<",\"contradictions\":"<<e.contradictions<<",\"branch_attempts\":"<<e.attempts
  <<",\"rejected_assignments\":"<<e.rejected<<",\"paths_evaluated\":"<<e.paths<<",\"path_steps\":"<<e.steps
  <<",\"single_hit_first\":"<<e.single_hit_first<<",\"max_depth\":"<<e.maxdepth<<",\"best_prefix_equations\":"<<e.bestprefix
  <<",\"equations\":"<<count<<",\"deepest_contradiction_t\":"<<e.deepest_t<<",\"nodes_by_depth\":[";
 for(int i=0;i<(int)e.at_depth.size();i++){if(i)o<<',';o<<e.at_depth[i];}o<<"],\"contradictions_by_t\":[";
 for(int i=0;i<(int)e.fail_t.size();i++){if(i)o<<',';o<<e.fail_t[i];}o<<"],\"solutions\":[";
 for(int k=0;k<(int)e.solutions.size();k++){if(k)o<<',';o<<'[';for(int z=0;z<=e.a;z++){if(z)o<<',';o<<'[';for(int x=0;x<e.n;x++){if(x)o<<',';o<<e.solutions[k][z][x];}o<<']';}o<<']';}o<<"]}\n";
}
