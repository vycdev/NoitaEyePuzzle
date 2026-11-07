// One stated fix: observation-corrected scoring. Acceptance still uses exact replay.
#include "rt1171_native.hpp"
struct Search {
 Problem p;vector<int>r;vector<Action>U,T,best;vector<Key>keys;mt19937_64 rng;Clock::time_point start;
 string progresspath; double nextreport=10; uint64_t proposals=0,accepted=0,restarts=0,certifications=0;int bestscore=-1,total=0;bool capped=false;
 Search(Problem z):p(z),r(readers(p)),T(p.fixed),rng(p.seed),start(Clock::now()){for(auto row:p.ct)total+=row.size();if(p.n<=6)U=universe(p);}
 double elapsed(){return chrono::duration<double>(Clock::now()-start).count();}
 Action randomAction(int x){if(p.isfixed[x])return p.fixed[x];for(;;){int u=rng()%p.n,v=rng()%p.n,w=rng()%p.n,z=rng()%p.n;if(u>v)swap(u,v);if(w>z)swap(w,z);if(v>z){swap(u,w);swap(v,z);}Action t{u,v,w,z};if((rng()%8192)==0)t={};if(legal(p,t,x))return t;}}
 Action proposal(int x,Action t){if((rng()%5)==0)return randomAction(x);for(int k=0;k<20;k++){Action s=t;int which=rng()%4,val=rng()%p.n;if(which==0)s.u=val;if(which==1)s.v=val;if(which==2)s.w=val;if(which==3)s.z=val;if(legal(p,s,x))return s;}return randomAction(x);}
 int score(const vector<Action>&t,vector<int>*outq=nullptr){
  bool hidden=p.q[0]<0;int count[83][83]{};int sc=0;
  for(int b=0;b<p.B;b++){
   array<int,83>d{},pos{};iota(d.begin(),d.end(),0);iota(pos.begin(),pos.end(),0);int h=0;
   auto exchange=[&](int i,int j){swap(d[i],d[j]);pos[d[i]]=i;pos[d[j]]=j;};
   for(size_t j=0;j<p.ct[b].size();j++){
    int x=p.pt[b][j];if(x<0)return -1;int slot=(h+r[x])%p.n,card=d[slot],g=p.ct[b][j];
    if(hidden)count[card][g]++;
    else if(card==p.q[g])sc++;
    else exchange(slot,pos[p.q[g]]); // Proposal guidance only: explicitly counted discrepancy repair.
    h=(h+1)%p.n;auto z=t[x];if(!z.id()){exchange((h+z.u)%p.n,(h+z.v)%p.n);exchange((h+z.w)%p.n,(h+z.z)%p.n);}
   }
  }
  if(hidden){ // Exact maximum-weight bijection, Hungarian shortest augmenting paths.
   vector<int>u(p.n+1),v(p.n+1),match(p.n+1),way(p.n+1);
   for(int i=1;i<=p.n;i++){match[0]=i;int j0=0;vector<int>minv(p.n+1,1000000);vector<bool>used(p.n+1,false);do{used[j0]=true;int i0=match[j0],delta=1000000,j1=0;for(int j=1;j<=p.n;j++)if(!used[j]){int cur=-count[i0-1][j-1]-u[i0]-v[j];if(cur<minv[j]){minv[j]=cur;way[j]=j0;}if(minv[j]<delta){delta=minv[j];j1=j;}}for(int j=0;j<=p.n;j++)if(used[j]){u[match[j]]+=delta;v[j]-=delta;}else minv[j]-=delta;j0=j1;}while(match[j0]!=0);do{int j1=way[j0];match[j0]=match[j1];j0=j1;}while(j0);}
   vector<int>q(p.n);for(int j=1;j<=p.n;j++){q[j-1]=match[j]-1;sc+=count[match[j]-1][j-1];}if(outq)*outq=q;
  }else if(outq)*outq=p.q;return sc;
 }
 void reduced(){vector<int>q=p.q;bool hidden=find(q.begin(),q.end(),-1)!=q.end();if(hidden)iota(q.begin(),q.end(),0);vector<vector<Action>>opts(p.a);for(int x=0;x<p.a;x++){if(p.isfixed[x])opts[x]={p.fixed[x]};else {for(auto t:U)if(legal(p,t,x))opts[x].push_back(t);shuffle(opts[x].begin(),opts[x].end(),rng);}}
  // Finite exhaustive proposal schedule is solely the reduced certification audit.
  do{auto visit=[&](auto&&self,int x)->void{if(x==p.a){proposals++;Key k;certifications++;if(check(p,T,q,k))keys.push_back(k);return;}for(auto t:opts[x]){T[x]=t;self(self,x+1);}};visit(visit,0);if(!hidden)break;}while(next_permutation(q.begin(),q.end()));bestscore=keys.empty()?0:total;
 }
 void run(){if(obviousFault(p))return;if(p.n<=6){reduced();return;}for(auto row:p.pt)for(int x:row)if(x<0)throw runtime_error("rung requires full plaintext");vector<int>movable;for(int x=1;x<p.a;x++)if(!p.isfixed[x])movable.push_back(x);
  for(int x=0;x<p.a;x++)T[x]=p.isfixed[x]?p.fixed[x]:randomAction(x);int sc=score(T);best=T;bestscore=sc;double lastRestart=0;
  while(elapsed()<p.cap){
   if(sc==total){vector<int>q;score(T,&q);Key k;certifications++;if(check(p,T,q,k)){keys.push_back(k);return;}}
   if(movable.empty())return;
   double now=elapsed();if(!progresspath.empty()&&now>=nextreport){ofstream f(progresspath);f<<"{\"status\":\"RUNNING\",\"seconds\":"<<now<<",\"best_observation_corrected_score\":"<<bestscore<<",\"raw_move_evaluations\":"<<proposals<<"}\n";nextreport=now+10;}double phase=fmod(now-lastRestart,30.0)/30.0;double temp=8.0*pow(.025,phase)+.15;
   if(now-lastRestart>=30){restarts++;lastRestart=now;if(restarts%3==0){for(int x:movable)T[x]=randomAction(x);}else{T=best;int changes=2+rng()%7;while(changes--){int x=movable[rng()%movable.size()];T[x]=randomAction(x);}}sc=score(T);}
   int x=movable[rng()%movable.size()];Action old=T[x];T[x]=proposal(x,old);int ns=score(T);proposals++;
   if(ns>=sc||generate_canonical<double,53>(rng)<exp((ns-sc)/temp)){accepted++;sc=ns;if(sc>bestscore){bestscore=sc;best=T;}}else T[x]=old;
  }capped=true;
 }
 void output(const char*path){ofstream o(path);o<<"{\"method\":\"YFIX\",\"status\":\""<<(keys.empty()?(capped?"CAPPED":"UNSAT"):"SAT")<<"\",\"seconds\":"<<elapsed()<<",\"proposals\":"<<proposals<<",\"accepted\":"<<accepted<<",\"restarts\":"<<restarts<<",\"certifications\":"<<certifications<<",\"best_score\":"<<bestscore<<",\"total_cells\":"<<total<<",\"best_proposal_tapes\":[";for(int x=0;x<p.a;x++){if(x)o<<',';auto t=best.empty()?Action{}:best[x];if(t.id())o<<"[]";else o<<"[["<<t.u<<','<<t.v<<"],["<<t.w<<','<<t.z<<"]]";}o<<"],\"keys\":[";for(size_t i=0;i<keys.size();i++){if(i)o<<',';jsonKey(o,keys[i]);}o<<"]}\n";}
};
int main(int argc,char**argv){try{Search s(load(argv[1]));s.progresspath=string(argv[2])+".progress.json";s.run();s.output(argv[2]);}catch(const exception&e){cerr<<e.what()<<'\n';return 2;}return 0;}
