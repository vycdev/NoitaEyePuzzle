// Synthetic-only exact chronological card-trajectory search.
// Dnext = D S T_b; positions evolve by T_b Q, Q = inverse(S).
// Unqueried transpositions are NOT guessed: a fixed-point query only excludes
// its position from the eventual swap. Q entries are assigned only on demand.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <functional>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <tuple>
#include <vector>
#ifdef _WIN32
#include <windows.h>
#endif
using namespace std;
double awake(){
#ifdef _WIN32
 ULONGLONG t;if(!QueryUnbiasedInterruptTime(&t))throw runtime_error("awake clock");return t/1e7;
#else
 return chrono::duration<double>(chrono::steady_clock::now().time_since_epoch()).count();
#endif
}
struct Wake{Wake(){
#ifdef _WIN32
 if(!SetThreadExecutionState(ES_CONTINUOUS|ES_SYSTEM_REQUIRED))throw runtime_error("wake request");
#endif
}~Wake(){
#ifdef _WIN32
 SetThreadExecutionState(ES_CONTINUOUS);
#endif
}};
struct Input{int n,a,m;vector<vector<int>>ct,known;};
Input input(string path){ifstream f(path);Input p;if(!(f>>p.n>>p.a>>p.m))throw runtime_error("header");if(p.n<2||p.n>83||p.a<1||p.a>30||2*p.a>p.n||p.m<1||p.m>20)throw runtime_error("bounds");for(int i=0;i<p.m;i++){int l,k;f>>l>>k;if(k!=l||l>1000)throw runtime_error("this version requires full known plaintext");vector<int>c(l),s(k);for(int&x:c){f>>x;if(x<0||x>=p.n)throw runtime_error("card");}for(int&x:s){f>>x;if(x<0||x>=p.a)throw runtime_error("letter");}p.ct.push_back(c);p.known.push_back(s);}if(!f)throw runtime_error("truncated");return p;}
struct Obs{int msg,t,b,c;};
struct Solver{
 Input p;int n,a;array<int,83>q,qi,owner;array<int,30>read,ta,tb;array<array<unsigned char,83>,30>blocked{};
 vector<Obs>obs;double start,deadline;bool expired=false;int hintmask=0;
 long long nodes=0,walks=0,steps=0,conflicts=0,qbranches=0,tbranches=0,rbranches=0,forced=0,leaves=0,completions=0,invalid=0;
 int maxobs=0,maxdepth=0;array<int,83>foundq;array<int,30>foundr,founda,foundb;vector<vector<int>>foundtext;
 Solver(Input pp,double seconds,string hint):p(pp),n(p.n),a(p.a){start=awake();deadline=start+seconds;q.fill(-1);qi.fill(-1);owner.fill(-1);read.fill(-1);ta.fill(-2);tb.fill(-2);
  if(!hint.empty()&&hint!="-"){ifstream f(hint);f>>hintmask;vector<int>qq(n),rr(a);vector<pair<int,int>>tt(a);for(int&v:qq)f>>v;for(int&v:rr)f>>v;for(auto&[x,y]:tt)f>>x>>y;if(!f)throw runtime_error("hint");if(hintmask&1)for(int i=0;i<n;i++){q[i]=qq[i];qi[qq[i]]=i;}if(hintmask&2)for(int b=0;b<a;b++){read[b]=rr[b];owner[rr[b]]=b;}if(hintmask&4)for(int b=0;b<a;b++){ta[b]=tt[b].first;tb[b]=tt[b].second;}}
  // Equal reset prefixes represent the same state. Keep the first output at
  // each (prefix,letter); contradictory duplicate observations are retained.
  vector<pair<vector<int>,int>>seen;
  for(int t=0;t<1000;t++){bool any=false;for(int m=0;m<p.m;m++)if(t<(int)p.known[m].size()){any=true;vector<int>prefix(p.known[m].begin(),p.known[m].begin()+t+1);auto z=make_pair(prefix,p.ct[m][t]);if(find(seen.begin(),seen.end(),z)==seen.end()){obs.push_back({m,t,p.known[m][t],p.ct[m][t]});seen.push_back(z);}}if(!any)break;}
 }
 bool timeup(){if((nodes&4095)==0&&awake()>=deadline)expired=true;return expired;}
 int trans(int b,int x)const{if(ta[b]==-2)return blocked[b][x]?x:-1;if(x==ta[b])return tb[b];if(x==tb[b])return ta[b];return x;}
 bool legal_partial()const{
  for(int b=0;b<a;b++)if(read[b]>=0){int v=q[read[b]];if(v<0)continue;if(owner[v]>=0)return false;int z=trans(b,v);if(z>=0&&owner[z]>=0)return false;}
  return true;
 }
 bool setq(int x,int y){if(q[x]>=0)return q[x]==y;if(qi[y]>=0)return false;q[x]=y;qi[y]=x;if(!legal_partial()){q[x]=-1;qi[y]=-1;return false;}return true;}
 bool sett(int b,int x,int y){if(x==y){int z=trans(b,x);return z<0||z==x;}if(ta[b]!=-2)return trans(b,x)==y;if(blocked[b][x]||blocked[b][y])return false;return true;}
 bool next(int oi,int depth){maxobs=max(maxobs,oi);maxdepth=max(maxdepth,depth);if(oi==(int)obs.size())return finish();auto o=obs[oi];if(read[o.b]>=0)return walk(oi,0,o.t,o.c,read[o.b],depth);return walk(oi,0,o.t,o.c,-1,depth);}
 // An observation is a path from its card label at reset to its read site.
 // Evaluate known edges from both ends. A last unresolved edge is forced.
 bool walk(int oi,int l,int r,int x,int y,int depth){
  nodes++;walks++;maxdepth=max(maxdepth,depth);if(timeup())return false;auto o=obs[oi];const auto&word=p.known[o.msg];
  while(l<r){int b=word[l],v=q[x];if(v<0)break;int z=trans(b,v);if(z<0)break;x=z;l++;steps++;}
  while(l<r&&y>=0){int b=word[r-1],v=trans(b,y);if(v<0||qi[v]<0)break;y=qi[v];r--;steps++;}
  if(l==r){if(y>=0){if(x!=y){conflicts++;return false;}return next(oi+1,depth);}int b=o.b;if(owner[x]>=0){conflicts++;return false;}read[b]=x;owner[x]=b;bool ok=legal_partial()&&next(oi+1,depth+1);read[b]=-1;owner[x]=-1;return ok;}
  int b=word[l];
  if(r-l==1&&y>=0){
   // Q(x) followed by an involution T_b must end at y.
   int v=q[x],z=trans(b,y);
   if(v>=0)return choose_t(oi,l,r,x,y,b,v,true,depth);
   if(z>=0){if(qi[z]>=0){conflicts++;return false;}forced++;if(!setq(x,z)){conflicts++;return false;}bool ok=walk(oi,l,r,x,y,depth+1);q[x]=-1;qi[z]=-1;return ok;}
   // Try T_b fixing y first; otherwise its one partner determines Q(x).
   return choose_t(oi,l,r,x,y,b,y,false,depth);
  }
  // Prefer an unresolved T query to a broad Q assignment, on either end.
  if(q[x]>=0)return choose_t(oi,l,r,x,y,b,q[x],true,depth);
  if(y>=0){int br=word[r-1],z=trans(br,y);if(z<0)return choose_t(oi,l,r,x,y,br,y,false,depth);if(qi[z]<0){qbranches++;for(int u=0;u<n;u++)if(q[u]<0){if(!setq(u,z))continue;bool ok=walk(oi,l,r,x,y,depth+1);q[u]=-1;qi[z]=-1;if(ok)return true;if(expired)return false;}conflicts++;return false;}}
  qbranches++;for(int z=0;z<n;z++)if(qi[z]<0){if(!setq(x,z))continue;bool ok=walk(oi,l,r,x,y,depth+1);q[x]=-1;qi[z]=-1;if(ok)return true;if(expired)return false;}conflicts++;return false;
 }
 bool choose_t(int oi,int l,int r,int x,int y,int b,int at,bool forward,int depth){
  int z=trans(b,at);if(z>=0){conflicts++;return false;}tbranches++;
  // A one-edge path with known Q forces the involution query exactly.
  int required=-1;if(r-l==1&&y>=0&&q[x]>=0)required=forward?y:q[x];
  if(required<0||required==at){blocked[b][at]=1;bool ok=legal_partial()&&walk(oi,l,r,x,y,depth+1);blocked[b][at]=0;if(ok)return true;if(expired)return false;}
  for(int partner=0;partner<n;partner++)if(partner!=at&&!blocked[b][partner]&&(required<0||required==partner)){
   ta[b]=min(at,partner);tb[b]=max(at,partner);bool ok=legal_partial()&&walk(oi,l,r,x,y,depth+1);ta[b]=tb[b]=-2;if(ok)return true;if(expired)return false;
  }
  conflicts++;return false;
 }
 bool finish(){leaves++;auto saveq=q,saveqi=qi,saveowner=owner;auto saver=read,savea=ta,saveb=tb;for(int b=0;b<a;b++)if(ta[b]==-2)ta[b]=tb[b]=-1;bool ok=complete_reads(0);q=saveq;qi=saveqi;owner=saveowner;read=saver;ta=savea;tb=saveb;return ok;}
 bool complete_reads(int b){while(b<a&&read[b]>=0)b++;if(b==a)return complete_q();rbranches++;for(int v=0;v<n;v++)if(owner[v]<0){read[b]=v;owner[v]=b;if(legal_partial()&&complete_reads(b+1))return true;read[b]=-1;owner[v]=-1;if(awake()>=deadline){expired=true;return false;}}return false;}
 bool complete_q(){
  // Exact bipartite completion of unqueried Q rows. No search over unused
  // named table entries. Assigned rows are fixed and cannot be displaced.
  completions++;auto saveq=q,saveqi=qi;array<int,83>match;match.fill(-1);
  auto allowed=[&](int x,int y){int b=owner[x];return b<0||(owner[y]<0&&owner[trans(b,y)]<0);};
  function<bool(int,array<unsigned char,83>&)>aug=[&](int x,array<unsigned char,83>&seen){for(int y=0;y<n;y++)if(qi[y]<0&&!seen[y]&&allowed(x,y)){seen[y]=1;if(match[y]<0||aug(match[y],seen)){match[y]=x;return true;}}return false;};
  for(int x=0;x<n;x++)if(q[x]<0){array<unsigned char,83>seen{};if(!aug(x,seen)){conflicts++;return false;}}
  for(int y=0;y<n;y++)if(match[y]>=0){q[match[y]]=y;qi[y]=match[y];}
  bool ok=validate();q=saveq;qi=saveqi;return ok;
 }
 bool validate(){
  if(!legal_partial())return false;vector<vector<int>>text;
  for(int m=0;m<p.m;m++){array<int,83>pos; iota(pos.begin(),pos.end(),0);vector<int>s;for(int t=0;t<(int)p.ct[m].size();t++){int b=owner[pos[p.ct[m][t]]];if(b<0||(t<(int)p.known[m].size()&&b!=p.known[m][t])){invalid++;return false;}s.push_back(b);for(int c=0;c<n;c++)pos[c]=trans(b,q[pos[c]]);}text.push_back(s);}
  foundq=q;foundr=read;founda=ta;foundb=tb;foundtext=text;return true;
 }
 vector<array<int,83>>decks;vector<pair<int,int>>events;
 bool eager(){
  for(int i=0;i<n;i++)if(q[i]<0)throw runtime_error("eager needs supplied S");
  decks.resize(p.m);for(auto&d:decks)iota(d.begin(),d.end(),0);
  for(int t=0;t<1000;t++){bool any=false;for(int m=0;m<p.m;m++)if(t<(int)p.known[m].size()){events.push_back({m,t});any=true;}if(!any)break;}
  return eager_step(0,0);
 }
 bool eager_step(int ei,int depth){
  nodes++;maxobs=max(maxobs,ei);maxdepth=max(maxdepth,depth);if(timeup())return false;
  if(ei==(int)events.size())return finish();auto[m,t]=events[ei];int b=p.known[m][t],c=p.ct[m][t],r=decks[m][c];bool added=false;
  if(read[b]<0){if(owner[r]>=0){conflicts++;return false;}read[b]=r;owner[r]=b;added=true;}else if(read[b]!=r){conflicts++;return false;}
  bool ok=false;
  if(legal_partial()){
   if(t+1==(int)p.ct[m].size())ok=eager_step(ei+1,depth);
   else if(ta[b]!=-2)ok=eager_update(ei,depth,m,b);
   else{
    tbranches++;int at=-1,required=-1;
    if(t+1<(int)p.known[m].size()&&read[p.known[m][t+1]]>=0){at=read[p.known[m][t+1]];required=q[decks[m][p.ct[m][t+1]]];}
    if(at<0||required==at){ta[b]=tb[b]=-1;ok=legal_partial()&&eager_update(ei,depth+1,m,b);ta[b]=tb[b]=-2;}
    if(!ok&&!expired){
     if(at>=0&&required!=at){ta[b]=min(at,required);tb[b]=max(at,required);forced++;ok=legal_partial()&&eager_update(ei,depth+1,m,b);ta[b]=tb[b]=-2;}
     else for(int u=0;u<n&&!ok&&!expired;u++)for(int v=u+1;v<n&&!ok&&!expired;v++)if(at<0||(u!=at&&v!=at)){ta[b]=u;tb[b]=v;ok=legal_partial()&&eager_update(ei,depth+1,m,b);ta[b]=tb[b]=-2;}
    }
   }
  }
  if(added){read[b]=-1;owner[r]=-1;}if(!ok)conflicts++;return ok;
 }
 bool eager_update(int ei,int depth,int m,int b){auto save=decks[m];for(int c=0;c<n;c++)decks[m][c]=trans(b,q[decks[m][c]]);steps+=n;bool ok=eager_step(ei+1,depth);decks[m]=save;return ok;}
 void output(string path,bool sat){ofstream o(path);if(!o)throw runtime_error("output");o.precision(12);o<<"{\"status\":\""<<(sat?"SAT":expired?"UNKNOWN":"UNSAT")<<"\",\"awake_seconds\":"<<awake()-start<<",\"nodes\":"<<nodes<<",\"trajectory_steps\":"<<steps<<",\"conflicts\":"<<conflicts<<",\"q_branches\":"<<qbranches<<",\"t_branches\":"<<tbranches<<",\"read_completion_branches\":"<<rbranches<<",\"forced_q\":"<<forced<<",\"leaf_keys\":"<<leaves<<",\"q_completions\":"<<completions<<",\"invalid_full_decodes\":"<<invalid<<",\"max_observations\":"<<maxobs<<",\"observations\":"<<obs.size()<<",\"max_depth\":"<<maxdepth<<",\"hint_mask\":"<<hintmask;
  auto arr=[&](auto&v,int len){o<<'[';for(int i=0;i<len;i++){if(i)o<<',';o<<v[i];}o<<']';};if(sat){array<int,83>s;for(int i=0;i<n;i++)s[foundq[i]]=i;o<<",\"key\":{\"S\":";arr(s,n);o<<",\"read\":";arr(foundr,a);o<<",\"transpositions\":[";for(int b=0;b<a;b++){if(b)o<<',';o<<'['<<founda[b]<<','<<foundb[b]<<']';}o<<"]},\"plaintext\":[";for(int m=0;m<p.m;m++){if(m)o<<',';arr(foundtext[m],foundtext[m].size());}o<<']';}o<<"}\n";
 }
};
int main(int argc,char**argv){try{if(argc<4)throw runtime_error("packet output seconds [hint] [lazy|eager]");Wake wake;Solver s(input(argv[1]),stod(argv[3]),argc>4?argv[4]:"");bool sat=s.legal_partial()&&((argc>5&&string(argv[5])=="eager")?s.eager():s.next(0,0));s.output(argv[2],sat);cout<<(sat?"SAT":s.expired?"UNKNOWN":"UNSAT")<<' '<<awake()-s.start<<" seconds "<<s.nodes<<" nodes\n";return 0;}catch(const exception&e){cerr<<e.what()<<'\n';return 2;}}
