// Step976 independent puzzle engine. Physical order definitions transcribed
// from step949. One joint MRV search interleaves initial-label positions and
// word coordinates at all reset-body frontiers; there is no crib-only phase.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <functional>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using Clock=chrono::steady_clock;
struct Body { vector<int> ct,crib; };
struct Front {int t=0; vector<int> text,deck;};
struct Engine {
 int N,A,R,B,mode,mutant; double cap; uint64_t limit;
 vector<Body> bodies; vector<vector<int>> domains; vector<int> fixed,w,bank,read,usedlabels;
 vector<vector<vector<int>>> actions; vector<vector<int>> cache;
 uint64_t words=0,nodes=0,branches=0,hits=0,leafchecks=0,rejects=0,totalwords=1;
 uint64_t wordbranches=0,earlynames=0,latenames=0;
 int maxdepth=0; bool stopped=false; Clock::time_point start;
 uint64_t covered=0; uint64_t subtree[7];
 vector<bool> active;
 unsigned actiondeps(int a,int p){
  if(!active[p])return 0;
  if(R==2)return 63;if(R==1||R==3)return 1u<<(a%6);
  if(R==4)return (1u<<(a%6))|1u;
  return (1u<<(a%6))|(1u<<((a+1)%6));
 }
 // Exact dependency-directed backjumping of complete words. No partial word
 // is simulated and no unknown action coordinate is lazily demanded.
 unsigned cribconflict(){
  vector<int>q=fixed,inv(N,-1);vector<unsigned>qd(N),pd(N);
  for(int l=0;l<N;l++)if(q[l]>=0)inv[q[l]]=l;
  for(auto&body:bodies){vector<int>d(N);iota(d.begin(),d.end(),0);vector<unsigned>dep(N);int z=0;
   for(int t=0;t<int(body.crib.size());t++){
    int a=body.crib[t],label=body.ct[t],site=read[(a+z)%A],p=d[site];unsigned m=dep[site];
    if(q[label]>=0&&q[label]!=p)return m|qd[label];
    if(inv[p]>=0&&inv[p]!=label)return m|pd[p];
    if(q[label]<0){q[label]=p;inv[p]=label;qd[label]=pd[p]=m;}
    vector<int>nd(N);vector<unsigned>np(N);
    if(t<3)for(int j=0;j<N;j++){nd[j]=d[(j+1)%N];np[j]=dep[(j+1)%N];}
    else {auto&m=motion(body.crib[t-3]);for(int j=0;j<N;j++){nd[j]=d[m[j]];np[j]=dep[m[j]]|actiondeps(body.crib[t-3],j);}}
    d=move(nd);dep=move(np);z+=a+1;if(t>=3)z-=body.crib[t-3]+1;
   }
  }
  return 64; // all known-prefix constraints admitted
 }
 vector<int> order(int n,int a) {
  vector<int> x(n);iota(x.begin(),x.end(),0);int z=a+w[a%6];
  if(R==0)sort(x.begin(),x.end(),[&](int i,int j){return array<int,3>{gcd(i+1,z+1),(i+w[(a+1)%6])%n,i}<array<int,3>{gcd(j+1,z+1),(j+w[(a+1)%6])%n,j};});
  if(R==1)for(int k=0;k<1+z%12;k++){vector<int> y;int m=(n+1)/2;for(int j=0;j<m;j++){y.push_back(x[j]);if(j+m<n)y.push_back(x[j+m]);}x=y;}
  if(R==2&&n>=2)for(int k=0;k<3;k++){
   for(int h=0;h<2;h++){int v=n-2+h,at=find(x.begin(),x.end(),v)-x.begin();x.erase(x.begin()+at);x.insert(x.begin()+(at+1+(a+w[k+3*h])%(h?4:3))%(n-1),v);}
   int i=find(x.begin(),x.end(),n-2)-x.begin(),j=find(x.begin(),x.end(),n-1)-x.begin();if(i>j)swap(i,j);vector<int> y(x.begin()+j+1,x.end());y.insert(y.end(),x.begin()+i,x.begin()+j+1);y.insert(y.end(),x.begin(),x.begin()+i);x=y;
  }
  if(R==3){int M=n+n%2;if(M>1){vector<int> r(M-1);iota(r.begin(),r.end(),1);rotate(r.begin(),r.begin()+z%(M-1),r.end());r.insert(r.begin(),0);x.clear();for(int i=0;i<M/2;i++)if(r[i]<n&&r[M-1-i]<n){x.push_back(r[i]);x.push_back(r[M-1-i]);}for(int i=0;i<n;i++)if(find(x.begin(),x.end(),i)==x.end())x.push_back(i);}}
  if(R==4){auto rev=[&](int i){int v=i^((z+w[0])%16),r=0;for(int b=0;b<4;b++)r=2*r+((v>>b)&1);return r;};sort(x.begin(),x.end(),[&](int i,int j){return pair<int,int>{rev(i),i}<pair<int,int>{rev(j),j};});}
  if(R==5){x.clear();vector<bool> seen(n);for(int j=0;j<n;j++){int i=(w[(a+1)%6]+j)%n,k=(z-i)%n;if(k<0)k+=n;if(i!=k&&!seen[i]&&!seen[k]){x.push_back(i);x.push_back(k);seen[i]=seen[k]=true;}}for(int i=0;i<n;i++)if(!seen[i])x.push_back(i);}
  return x;
 }
 int signature(int a){if(R==2){int s=0;for(int j=0;j<6;j++)s=s*max(A,16)+w[j];return s;}if(R==1||R==3)return w[a%6];if(R==4)return w[a%6]*max(A,16)+w[0];return w[a%6]*max(A,16)+w[(a+1)%6];}
 vector<vector<int>> maps;
 const vector<int>& motion(int a){
  int sig=signature(a);int id=-1;
  for(size_t j=0;j<cache[a].size();j+=2)if(cache[a][j]==sig){id=cache[a][j+1];break;}
  if(id>=0)return maps[id];
  vector<int> s0,s1;for(int j=0;j<min(14,A);j++)s0.push_back(read[j]);for(int j=0;j<N&&s1.size()<13;j++)if(bank[j]<0)s1.push_back(j);
  vector<int> pull(N);iota(pull.begin(),pull.end(),0);
  for(auto s:{s0,s1})if(s.size()>1){auto x=order(s.size(),a);for(int j=0;j+1<min(6,int(s.size()));j+=2)swap(pull[s[x[j]]],pull[s[x[j+1]]]);}
  for(int&v:pull)v=(v+(mutant==2?N-1:1))%N;
  maps.push_back(pull);cache[a].push_back(sig);cache[a].push_back(maps.size()-1);return maps.back();
 }
 bool timed(){if(stopped)return true;if((nodes+words)%1024==0&&chrono::duration<double>(Clock::now()-start).count()>=cap)stopped=true;return stopped;}
 struct Query {int p;unsigned need;};
 unsigned unknown(unsigned mask){unsigned out=0;for(int j=0;j<6;j++)if((mask&(1u<<j))&&w[j]<0)out|=1u<<j;return out;}
 Query backwards(int p,const Front&f,int b){
  for(int s=f.t-1;s>=0;s--){
   if(s<3)p=(p+(mutant==2?N-1:1))%N;
   else if(!active[p])p=(p+(mutant==2?N-1:1))%N;
   else {int a=f.text[s-3];unsigned m=unknown(actiondeps(a,p));if(m)return {-1,m};p=motion(a)[p];}
  }
  if(mutant==3&&b)p=(p+1)%N;
  return {p,0};
 }
 Query forwards(int p,const Front&f,int b){
  if(mutant==3&&b)p=(p+N-1)%N;
  for(int s=0;s<f.t;s++){
   int delta=mutant==2?N-1:1;p=(p+N-delta)%N;
   if(s>=3&&active[p]){int a=f.text[s-3];unsigned m=unknown(actiondeps(a,p));if(m)return {-1,m};p=(motion(a)[p]+N-delta)%N;}
  }
  return {p,0};
 }
 void finishwords(int j,vector<int>&q,vector<int>&inv,const vector<Front>&fs){
  if(stopped)return;
  if(j==6){words++;if(!timed())emit(q,inv,fs);return;}
  if(w[j]>=0){finishwords(j+1,q,inv,fs);return;}
  for(int a:domains[j]){w[j]=a;finishwords(j+1,q,inv,fs);if(stopped)break;}w[j]=-1;
 }
 struct Pending {int b,t,p,s;unsigned watch=0;};
 void joint(vector<int>q,vector<int>inv,vector<Front>fs,vector<Pending>pending,bool wordchange=true){
  nodes++;if(timed())return;
  // All known-path constraints form an independent store, including paths
  // beyond a blocked chronological frontier. Revisit it after a word change.
  // Naming branches inherit its bindings. Unknown-reader frontiers remain in
  // this same search rather than waiting for a separate crib search to finish.
  if(wordchange){vector<Pending>next;
   for(auto e:pending){
    if(e.watch&&w[__builtin_ctz(e.watch)]<0){next.push_back(e);continue;}
    while(e.s>=0){
     if(e.s<3)e.p=(e.p+(mutant==2?N-1:1))%N;
     else if(!active[e.p])e.p=(e.p+(mutant==2?N-1:1))%N;
     else {int a=bodies[e.b].crib[e.s-3];unsigned m=unknown(actiondeps(a,e.p));if(m){e.watch=m&-m;break;}e.p=motion(a)[e.p];}
     e.s--;
    }
    if(e.s>=0)next.push_back(e);
    else {if(mutant==3&&e.b)e.p=(e.p+1)%N;if(!force(q,inv,bodies[e.b].ct[e.t],e.p)){rejects++;return;}}
   }
   pending=move(next);
  }
  bool changed=true;
  while(changed){changed=false;
   for(int b=0;b<B;b++){auto&f=fs[b];auto&body=bodies[b];while(f.t<int(body.ct.size())){
    int label=body.ct[f.t],z=shift(f),a=-1;
    if(f.t<int(body.crib.size())){a=body.crib[f.t];auto r=backwards(read[(a+z)%A],f,b);if(r.need)break;
     if(!force(q,inv,label,r.p)){rejects++;return;}
    }else if(q[label]>=0){auto r=forwards(q[label],f,b);if(r.need)break;if(bank[r.p]<0){rejects++;return;}a=(bank[r.p]-z)%A;if(a<0)a+=A;}
    else break;
    f.text.push_back(a);f.t++;changed=true;
   }}
  }
  int depth=0;for(auto&f:fs)depth+=f.t;maxdepth=max(maxdepth,depth);
  int full=0;for(auto&b:bodies)full+=b.ct.size();
  if(depth==full){finishwords(0,q,inv,fs);return;}
  unsigned needed=0;vector<vector<int>> candidates(N);vector<bool> ready(N,false);
  for(int b=0;b<B;b++){auto&f=fs[b];auto&body=bodies[b];if(f.t==int(body.ct.size()))continue;int l=body.ct[f.t],z=shift(f);
   if(f.t<int(body.crib.size())){auto r=backwards(read[(body.crib[f.t]+z)%A],f,b);needed|=r.need;continue;}
   if(q[l]>=0){needed|=forwards(q[l],f,b).need;continue;}
   vector<int> cand;bool complete=true;
   for(int a=0;a<A;a++){auto r=backwards(read[(a+z)%A],f,b);if(r.need){needed|=r.need;complete=false;}else if(inv[r.p]<0)cand.push_back(r.p);}
   if(!complete)continue;
   sort(cand.begin(),cand.end());cand.erase(unique(cand.begin(),cand.end()),cand.end());
   if(ready[l]){vector<int> both;set_intersection(cand.begin(),cand.end(),candidates[l].begin(),candidates[l].end(),back_inserter(both));cand=move(both);}
   ready[l]=true;candidates[l]=move(cand);if(candidates[l].empty()){rejects++;return;}
  }
  int degree[6]={};for(auto&e:pending)if(e.watch){int j=__builtin_ctz(e.watch);degree[j]++;needed|=1u<<j;}
  int word=-1,label=-1;double score=1e100;
  for(int j=0;j<6;j++)if(needed&(1u<<j)){double s=double(domains[j].size())/(1+degree[j]);if(s<score){word=j;score=s;}}
  for(int l=0;l<N;l++)if(ready[l]){int fan=0;for(int b=0;b<B;b++)if(fs[b].t<int(bodies[b].ct.size())&&bodies[b].ct[fs[b].t]==l)fan++;
   double s=double(candidates[l].size())/(1+fan);if(s<score){label=l;word=-1;score=s;}
  }
  if(word>=0){for(int a:domains[word]){w[word]=a;branches++;wordbranches++;joint(q,inv,fs,pending);if(stopped)break;}w[word]=-1;return;}
  if(label<0){cerr<<"FAILED_CONTROL no joint variable\n";exit(9);}
  for(int p:candidates[label]){branches++;if(pending.empty())latenames++;else earlynames++;auto nq=q,ni=inv;if(force(nq,ni,label,p))joint(move(nq),move(ni),fs,pending,false);if(stopped)return;}
 }
 void advance(Front&f,int a){
  int t=f.t;f.text.push_back(a);vector<int> d(N);
  if(t<3){for(int p=0;p<N;p++)d[p]=f.deck[(p+(mutant==2?N-1:1))%N];}
  else {auto &m=motion(f.text[t-3]);for(int p=0;p<N;p++)d[p]=f.deck[m[p]];}
  f.deck=move(d);f.t++;
 }
 int shift(const Front&f){int z=0;for(int j=max(0,f.t-3);j<f.t;j++)z+=f.text[j]+1;return z;}
 bool force(vector<int>&q,vector<int>&inv,int label,int p){
  if(mutant==1)swap(label,p);
  if((q[label]>=0&&q[label]!=p)||(inv[p]>=0&&inv[p]!=label))return false;q[label]=p;inv[p]=label;return true;
 }
 bool verify(const vector<int>&q,const vector<Front>&fs){
  leafchecks++;vector<int> initial(N,-1);for(int l=0;l<N;l++)initial[q[l]]=l;
  for(int b=0;b<B;b++){vector<int> d=initial;const auto&text=fs[b].text;
   for(int t=0;t<int(text.size());t++){
    int z=0;for(int j=max(0,t-3);j<t;j++)z+=text[j]+1;
    if(d[read[(text[t]+z)%A]]!=bodies[b].ct[t])return false;
    vector<int> nd(N);if(t<3)for(int p=0;p<N;p++)nd[p]=d[(p+1)%N];else {auto&m=motion(text[t-3]);for(int p=0;p<N;p++)nd[p]=d[m[p]];}d=move(nd);
   }
  }return true;
 }
 void emit(vector<int>q,vector<int>inv,const vector<Front>&fs){
  vector<int> missing,sites;for(int l=0;l<N;l++)if(q[l]<0)missing.push_back(l);for(int p=0;p<N;p++)if(inv[p]<0)sites.push_back(p);
  do {for(size_t j=0;j<missing.size();j++)q[missing[j]]=sites[j];
   if(!verify(q,fs)){cerr<<"FAILED_CONTROL leaf replay\n";exit(8);}hits++;
   cout<<"{\"w\":[";for(int j=0;j<6;j++)cout<<(j?",":"")<<w[j];cout<<"],\"q\":[";for(int j=0;j<N;j++)cout<<(j?",":"")<<q[j];cout<<"],\"text\":[";for(int b=0;b<B;b++){cout<<(b?",":"")<<"[";for(int j=0;j<int(fs[b].text.size());j++)cout<<(j?",":"")<<fs[b].text[j];cout<<"]";}cout<<"]}\n";
   if(hits>=limit){stopped=true;return;}
  }while(mode&&next_permutation(sites.begin(),sites.end()));
 }
 void dfs(vector<int>q,vector<int>inv,vector<Front>fs){
  nodes++;if(timed())return;
  bool changed=true;
  while(changed){changed=false;
   for(int b=0;b<B;b++){auto&f=fs[b];auto&body=bodies[b];while(f.t<int(body.ct.size())){
    int l=body.ct[f.t],z=shift(f),a=-1;
    if(f.t<int(body.crib.size())){a=body.crib[f.t];int p=f.deck[read[(a+z)%A]];if(!force(q,inv,l,p)){rejects++;return;}}
    else if(q[l]>=0){int p=find(f.deck.begin(),f.deck.end(),q[l])-f.deck.begin();if(bank[p]<0){rejects++;return;}a=(bank[p]-z)%A;if(a<0)a+=A;}
    else break;
    advance(f,a);changed=true;
   }}
  }
  int depth=0,which=-1;vector<int> best;
  for(auto&f:fs)depth+=f.t;maxdepth=max(maxdepth,depth);
  if(depth==accumulate(bodies.begin(),bodies.end(),0,[](int n,const Body&b){return n+b.ct.size();})){emit(q,inv,fs);return;}
  // Candidate initial sites must satisfy every current occurrence of this label.
  for(int b=0;b<B;b++){auto&f=fs[b];if(f.t==int(bodies[b].ct.size()))continue;int l=bodies[b].ct[f.t];vector<int> candidates;
   for(int p=0;p<N;p++)if(inv[p]<0){bool ok=true;for(int c=0;c<B;c++){auto&g=fs[c];if(g.t<int(bodies[c].ct.size())&&bodies[c].ct[g.t]==l){int pos=find(g.deck.begin(),g.deck.end(),p)-g.deck.begin();if(bank[pos]<0){ok=false;break;}}}if(ok)candidates.push_back(p);}
   if(candidates.empty()){rejects++;return;}if(which<0||candidates.size()<best.size()){which=l;best=move(candidates);}
  }
  for(int p:best){branches++;auto nq=q,ni=inv;if(force(nq,ni,which,p))dfs(move(nq),move(ni),fs);if(stopped)return;}
 }
 void runword(){
  words++;if(timed())return;vector<int>q=fixed,inv(N,-1);for(int l=0;l<N;l++)if(q[l]>=0){if(inv[q[l]]>=0)return;inv[q[l]]=l;}
  vector<Front>fs(B);for(int b=0;b<B;b++){fs[b].deck.resize(N);iota(fs[b].deck.begin(),fs[b].deck.end(),0);if(mutant==3&&b)rotate(fs[b].deck.begin(),fs[b].deck.begin()+1,fs[b].deck.end());}
  dfs(move(q),move(inv),move(fs));
 }
 unsigned enumerate(int d){
  if(stopped)return 63;
  if(d==6){words++;if(timed())return 63;unsigned m=mutant?64:cribconflict();if(m!=64){rejects++;covered++;return m;}
   words--;runword();if(!stopped)covered++;return 63;
  }
  unsigned combined=0;size_t i=0;
  for(int v:domains[d]){w[d]=v;unsigned m=enumerate(d+1);i++;if(stopped)return 63;
   if(!(m&(1u<<d))){covered+=(domains[d].size()-i)*subtree[d+1];return m;}
   combined|=m;
  }
  return combined&~(1u<<d);
 }
 void run(){
  read.resize(A);bank.assign(N,-1);for(int a=0;a<A;a++){read[a]=N*a/A;bank[read[a]]=a;}cache.resize(A);w.resize(6);start=Clock::now();
  active.assign(N,false);for(int j=0;j<min(14,A);j++)active[read[j]]=true;
  int nonread=0;for(int p=0;p<N&&nonread<13;p++)if(bank[p]<0){active[p]=true;nonread++;}
  bool possible=true;vector<int> q=fixed,inv(N,-1);for(int l=0;l<N;l++)if(q[l]>=0)inv[q[l]]=l;
  // The first four emissions precede any word-dependent pull. This exact
  // root constraint avoids repeating an impossible menu entry for every word.
  if(!mutant)for(auto&b:bodies){int z=0;for(int t=0;t<min(4,int(b.crib.size()));t++){
   int p=(read[(b.crib[t]+z)%A]+t)%N;if(!force(q,inv,b.ct[t],p))possible=false;z+=b.crib[t]+1;
  }}
  subtree[6]=1;for(int d=5;d>=0;d--)subtree[d]=subtree[d+1]*domains[d].size();
  if(possible){
   w.assign(6,-1);vector<int> q=fixed,inv(N,-1);for(int l=0;l<N;l++)if(q[l]>=0)inv[q[l]]=l;
   vector<Front>fs(B);vector<Pending>pending;
   for(int b=0;b<B;b++){int z=0;for(int t=0;t<int(bodies[b].crib.size());t++){
    int a=bodies[b].crib[t];pending.push_back({b,t,read[(a+z)%A],t-1,0});z+=a+1;if(t>=3)z-=bodies[b].crib[t-3]+1;
   }}
   joint(move(q),move(inv),move(fs),move(pending));
  }
  double sec=chrono::duration<double>(Clock::now()-start).count();
  cout<<"{\"summary\":true,\"status\":\""<<(stopped?"UNKNOWN":(hits?"LEGAL":"EMPTY"))<<"\",\"exhaustive\":"<<(stopped?"false":"true")<<",\"seconds\":"<<sec<<",\"words\":"<<words<<",\"totalwords\":"<<totalwords<<",\"nodes\":"<<nodes<<",\"branches\":"<<branches<<",\"word_branches\":"<<wordbranches<<",\"early_naming_branches\":"<<earlynames<<",\"late_naming_branches\":"<<latenames<<",\"hits\":"<<hits<<",\"leafchecks\":"<<leafchecks<<",\"rejects\":"<<rejects<<",\"depth\":"<<maxdepth<<"}\n";
 }
};
int main(){Engine e;if(!(cin>>e.N>>e.A>>e.R>>e.B>>e.cap>>e.limit>>e.mode>>e.mutant))return 1;e.domains.resize(6);for(auto&d:e.domains){int n;cin>>n;d.resize(n);for(int&x:d)cin>>x;e.totalwords*=n;}e.fixed.resize(e.N);for(int&x:e.fixed)cin>>x;e.bodies.resize(e.B);for(auto&b:e.bodies){int n,k;cin>>n>>k;b.ct.resize(n);b.crib.resize(k);for(int&x:b.ct)cin>>x;for(int&x:b.crib)cin>>x;}e.run();}
