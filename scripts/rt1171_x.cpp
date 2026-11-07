// Method X: letter-ordered chronological exact search with explicit joint decks.
#include "rt1171_native.hpp"
struct Frame {array<int,83>d{};int head=0,pos=0;};
struct Solver {
 Problem p;vector<int>r;vector<Action>U,T;vector<bool>assigned;vector<Key>keys;Clock::time_point start;
 uint64_t attempts=0,nodes=0;bool capped=false,stop=false;int maxdepth=0;
 array<uint64_t,28>tried{},passed{},visits{},kill{};array<int,28>chosen{};vector<vector<uint64_t>>cellkill;vector<int>maxh;
 Solver(Problem z):p(z),r(readers(p)),T(p.fixed),assigned(p.isfixed),start(Clock::now()){U=universe(p);cellkill.resize(p.B);maxh.assign(p.B,0);for(int b=0;b<p.B;b++)cellkill[b].resize(p.ct[b].size());}
 double elapsed(){return chrono::duration<double>(Clock::now()-start).count();}
 bool timeout(){if((++attempts&16383)==0&&elapsed()>=p.cap){capped=true;stop=true;}return stop;}
 bool advance(vector<Frame>&f,vector<int>&q,vector<int>&inv,int dep){
  for(int b=0;b<p.B;b++){
   auto &s=f[b];int l=p.pt[b].size();
   while(s.pos<l){int x=p.pt[b][s.pos],card=s.d[(s.head+r[x])%p.n],g=p.ct[b][s.pos];
    if((q[g]>=0&&q[g]!=card)||(inv[card]>=0&&inv[card]!=g)){cellkill[b][s.pos]++;kill[dep]++;return false;}
    q[g]=card;inv[card]=g;maxh[b]=max(maxh[b],s.pos+1);
    if(!assigned[x])break;
    s.head=(s.head+1)%p.n;change(s.d,s.head,T[x],p.n);s.pos++;
   }
  }return true;
 }
 int select(const vector<Frame>&f){int best=-1,bscore=-1;for(int x=1;x<p.a;x++)if(!assigned[x]){int sc=0;for(int b=0;b<p.B;b++){int j=f[b].pos,l=p.pt[b].size();while(j<l&&(assigned[p.pt[b][j]]||p.pt[b][j]==x)){j++;sc++;}}if(sc>bscore){bscore=sc;best=x;}}return best;}
 void dfs(vector<Frame>f,vector<int>q,vector<int>inv,int dep){if(stop)return;nodes++;visits[dep]++;maxdepth=max(maxdepth,dep);if(!advance(f,q,inv,dep))return;
  int x=select(f);if(x<0){vector<int>unused;for(int i=0;i<p.n;i++)if(inv[i]<0)unused.push_back(i);int j=0;for(int g=0;g<p.n;g++)if(q[g]<0)q[g]=unused[j++];Key k;if(check(p,T,q,k)){keys.push_back(k);if(!p.all)stop=true;}return;}
  chosen[dep]=x;assigned[x]=true;
  if(p.isfixed[x])throw runtime_error("fixed selection");
  for(auto t:U){if(timeout())break;if(!legal(p,t,x))continue;tried[dep]++;T[x]=t;auto nf=f;auto nq=q,ni=inv;
   // Every newly checkable cell in all reset bodies is tested before descending.
   if(advance(nf,nq,ni,dep)){passed[dep]++;dfs(nf,nq,ni,dep+1);}if(stop)break;
  }assigned[x]=false;
 }
 void reduced(){vector<int>q=p.q;bool hidden=find(q.begin(),q.end(),-1)!=q.end();if(hidden)iota(q.begin(),q.end(),0);do{vector<vector<Action>>opts(p.a);for(int x=0;x<p.a;x++){if(p.isfixed[x])opts[x]={p.fixed[x]};else for(auto t:U)if(legal(p,t,x))opts[x].push_back(t);}auto loop=[&](auto&&self,int x)->void{if(stop)return;if(x==p.a){if(timeout())return;Key k;if(check(p,T,q,k)){keys.push_back(k);if(!p.all)stop=true;}return;}for(auto t:opts[x]){T[x]=t;self(self,x+1);if(stop)break;}};loop(loop,0);if(!hidden||stop)break;}while(next_permutation(q.begin(),q.end()));}
 void run(){if(obviousFault(p))return;bool full=true;for(auto row:p.pt)for(int v:row)full&=v>=0;if(p.n<=6&&(!full||p.q[0]<0)){reduced();return;}if(!full)throw runtime_error("rung requires full plaintext");vector<Frame>f(p.B);for(auto&s:f)iota(s.d.begin(),s.d.end(),0);vector<int>inv(p.n,-1);for(int g=0;g<p.n;g++)if(p.q[g]>=0)inv[p.q[g]]=g;dfs(f,p.q,inv,0);}
 void output(const char*path){ofstream o(path);o<<"{\"method\":\"X\",\"status\":\""<<(keys.empty()?(capped?"CAPPED":"UNSAT"):"SAT")<<"\",\"complete\":"<<(!capped&&(p.all||keys.empty())?"true":"false")<<",\"seconds\":"<<elapsed()<<",\"attempts\":"<<attempts<<",\"nodes\":"<<nodes<<",\"max_assigned_depth\":"<<maxdepth<<",\"keys\":[";for(size_t i=0;i<keys.size();i++){if(i)o<<',';jsonKey(o,keys[i]);}o<<"],\"tried_by_depth\":[";for(int i=0;i<p.a;i++){if(i)o<<',';o<<tried[i];}o<<"],\"passed_by_depth\":[";for(int i=0;i<p.a;i++){if(i)o<<',';o<<passed[i];}o<<"],\"visits_by_depth\":[";for(int i=0;i<p.a;i++){if(i)o<<',';o<<visits[i];}o<<"],\"last_chosen_letter_by_depth\":[";for(int i=0;i<p.a;i++){if(i)o<<',';o<<chosen[i];}o<<"],\"max_body_horizons\":";jsonInts(o,maxh);o<<",\"cell_rejections\":[";for(int b=0;b<p.B;b++){if(b)o<<',';o<<'[';for(size_t j=0;j<cellkill[b].size();j++){if(j)o<<',';o<<cellkill[b][j];}o<<']';}o<<"]}\n";}
};
int main(int argc,char**argv){try{Solver s(load(argv[1]));s.run();s.output(argv[2]);}catch(const exception&e){cerr<<e.what()<<'\n';return 2;}return 0;}
