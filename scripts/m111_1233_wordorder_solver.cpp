// Puzzle decoder with intrinsic inner-copy ties and prefix-product equality.
// Language ordering uses only the public pinned A27 table; legality is unchanged.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using Clock=chrono::steady_clock;
struct Move { int site; vector<vector<int>> cycles; };
struct Engine {
 int lens[9], cid[9][140], ct[9][140], pos[9], sig[83], invsig[83], h[9][83];
 int nvar,nkey,mode,supplied_key,total=0; double cap; bool stopped=false,solved=false;
 uint64_t nodes=0,leaves=0; vector<int> val,initial; vector<array<Move,27>> actions;
 int supplied[83],solution_key=-1; vector<int> solution_val; array<int,83> solution_sig;vector<vector<int>> neighbors;
 Clock::time_point start,last_report;string progress_path;int max_depth=0;
 vector<int> resets;
 vector<double> lm;vector<vector<array<int,4>>> contexts;
 double rank_letter(int cl,int z){double score=0;for(const auto& q:contexts[cl]){int ix=0;bool known=true;for(int c:q){int v=c==cl?z:val[c];if(v<0){known=false;break;}ix=ix*27+v;}if(known)score+=lm[ix];}return score;}
 bool bridge_seen[2]={false,false};int bridge_h[2][83];
 bool timed(){
  if((nodes&1023)!=0)return false;auto now=Clock::now();
  if(chrono::duration<double>(now-last_report).count()>=30){ofstream p(progress_path+".tmp");p<<nodes<<' '<<max_depth<<' '<<chrono::duration<double>(now-start).count()<<'\n';p.close();rename((progress_path+".tmp").c_str(),progress_path.c_str());last_report=now;}
  if(chrono::duration<double>(now-start).count()>=cap){stopped=true;return true;}return false;
 }
 bool compatible(int b,int z,const array<Move,27>& a){int ix=h[b][a[z].site],g=ct[b][pos[b]];return (sig[ix]<0&&invsig[g]<0)||sig[ix]==g;}
 bool dfs(int done,int key){
  ++nodes;max_depth=max(max_depth,done);if(stopped||timed())return false;
  if(done==total){
   ++leaves; solved=true;solution_key=key;solution_val=val;
   copy(sig,sig+83,solution_sig.begin());vector<int> missing;
   for(int g=0;g<83;++g)if(invsig[g]<0)missing.push_back(g);
   int j=0;for(int x=0;x<83;++x)if(solution_sig[x]<0)solution_sig[x]=missing[j++];
   return true;
  }
  int chosen=-1,best=28; vector<int> candidates;
  const auto& act=actions[key];
  for(int b=0;b<9;++b){
   if(pos[b]>=lens[b])continue;
   int cl=cid[b][pos[b]];vector<int> cand;
   auto legal=[&](int z){if(initial[cl]==-2&&(z<23||z>25))return false;for(int other:neighbors[cl])if(val[other]==z)return false;return compatible(b,z,act);};
   if(val[cl]>=0){if(legal(val[cl]))cand.push_back(val[cl]);}
   else{
    // Public natural-rank frequency order is a heuristic, not a source oracle.
    static const int order[27]={26,4,19,0,14,8,13,18,7,17,3,11,2,20,12,22,5,6,24,15,1,21,10,9,23,16,25};
    for(int z:order)if(legal(z))cand.push_back(z);
   }
   if(cand.empty())return false;
   if((int)cand.size()<best||((int)cand.size()==best&&(chosen<0||pos[b]<pos[chosen]))){chosen=b;best=cand.size();candidates=move(cand);}
  }
  int b=chosen,t=pos[b],cl=cid[b][t],g=ct[b][t];
  if(candidates.size()>1){vector<pair<double,int>> ranked;for(int z:candidates)ranked.push_back({rank_letter(cl,z),z});stable_sort(ranked.begin(),ranked.end(),[](auto a,auto b){return a.first>b.first;});candidates.clear();for(auto q:ranked)candidates.push_back(q.second);}
  for(int z:candidates){
   bool newval=val[cl]<0; if(newval)val[cl]=z;
   const Move& mv=act[z];int ix=h[b][mv.site]; bool bind=sig[ix]<0;
   if(bind){sig[ix]=g;invsig[g]=ix;}
   for(const auto& cy:mv.cycles){int v=h[b][cy[0]];for(size_t j=0;j+1<cy.size();++j)h[b][cy[j]]=h[b][cy[j+1]];h[b][cy.back()]=v;}
   ++pos[b]; bool reset=find(resets.begin(),resets.end(),pos[b])!=resets.end();array<int,83> saved;
   if(reset){copy(h[b],h[b]+83,saved.begin());iota(h[b],h[b]+83,0);}
   // Compare the two prefix products. Do not reset or overwrite either deck.
   int capture=(b==5&&pos[b]==54)?0:(b==7&&pos[b]==58)?1:-1;
   if(capture>=0){copy(h[b],h[b]+83,bridge_h[capture]);bridge_seen[capture]=true;}
   bool bridge_ok=!(bridge_seen[0]&&bridge_seen[1])||equal(bridge_h[0],bridge_h[0]+83,bridge_h[1]);
   if(bridge_ok&&dfs(done+1,key))return true;
   if(capture>=0)bridge_seen[capture]=false;
   if(reset)copy(saved.begin(),saved.end(),h[b]);--pos[b];
   for(const auto& cy:mv.cycles){int v=h[b][cy.back()];for(size_t j=cy.size()-1;j>0;--j)h[b][cy[j]]=h[b][cy[j-1]];h[b][cy[0]]=v;}
   if(bind){sig[ix]=-1;invsig[g]=-1;}if(newval)val[cl]=-1;
   if(stopped)return false;
  }
  return false;
 }
 void run(){
  start=Clock::now();last_report=start;
  for(int k=0;k<nkey&&!stopped;++k){
   if(mode==1&&k!=supplied_key)continue;
   val=initial;fill(sig,sig+83,-1);fill(invsig,invsig+83,-1);
   if(mode==1)for(int x=0;x<83;++x){sig[x]=supplied[x];invsig[sig[x]]=x;}
   fill(pos,pos+9,0);bridge_seen[0]=bridge_seen[1]=false;for(auto& row:h)iota(row,row+83,0);
   if(dfs(0,k))break;
  }
 }
};
int main(int argc,char**argv){
 if(argc!=4)return 2;ifstream in(argv[1]);Engine e;int version,nreset;in>>version;if(version!=1233)return 3;
 for(int& n:e.lens){in>>n;e.total+=n;}in>>e.nvar>>e.nkey>>e.cap>>e.mode>>e.supplied_key;
 in>>nreset;for(int j=0;j<nreset;++j){int t;in>>t;e.resets.push_back(t);}
 for(int& x:e.supplied)in>>x;e.initial.resize(e.nvar);for(int&x:e.initial)in>>x;
 int nneq;in>>nneq;e.neighbors.resize(e.nvar);for(int j=0;j<nneq;++j){int a,b;in>>a>>b;e.neighbors[a].push_back(b);e.neighbors[b].push_back(a);}
 for(int b=0;b<9;++b)for(int t=0;t<e.lens[b];++t)in>>e.cid[b][t];
 for(int b=0;b<9;++b)for(int t=0;t<e.lens[b];++t)in>>e.ct[b][t];
 e.actions.resize(e.nkey);
 for(auto& key:e.actions)for(auto& a:key){
  in>>a.site;array<int,83>p;array<bool,83>used{};for(int& x:p)in>>x;
  for(int x=0;x<83;++x)if(!used[x]){vector<int>cy;int y=x;do{used[y]=true;cy.push_back(y);y=p[y];}while(y!=x);if(cy.size()>1)a.cycles.push_back(move(cy));}
 }
 if(!in)return 4;
 e.lm.resize(531441);ifstream lm(argv[3],ios::binary);lm.seekg(128);lm.read(reinterpret_cast<char*>(e.lm.data()),e.lm.size()*sizeof(double));if(!lm)return 5;
 e.contexts.resize(e.nvar);for(int b=0;b<9;++b)for(int t=0;t+3<e.lens[b];++t){array<int,4> q;for(int j=0;j<4;++j)q[j]=e.cid[b][t+j];for(int c:q)e.contexts[c].push_back(q);}for(auto& q:e.contexts){sort(q.begin(),q.end());q.erase(unique(q.begin(),q.end()),q.end());}
 e.progress_path=string(argv[2])+".progress";e.run();ofstream out(argv[2]);
 out<<(e.solved?"SAT":e.stopped?"CAPPED":"UNSAT")<<' '<<e.nodes<<' '<<e.leaves<<' '<<chrono::duration<double>(Clock::now()-e.start).count()<<' '<<e.max_depth<<'\n';
 if(e.solved){out<<e.solution_key<<'\n';for(int x:e.solution_sig)out<<x<<' ';out<<'\n';for(int x:e.solution_val)out<<x<<' ';out<<'\n';}
 return 0;
}
