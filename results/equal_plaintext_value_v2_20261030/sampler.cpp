// Exact finite factor/automaton counter and backward sampler, step 408.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>
using namespace std;
using U=uint64_t;
struct Row { int code,p,q,div,s,v,c,d; };
int pw(int a,int b){int x=1;while(b--)x*=a;return x;}
struct Model {
 int n,A,o,k,l,o2,S,C,T[3],tail; bool lf;
 vector<int> bank; vector<vector<vector<int>>> acts;
 Model(int nn,int aa,string mode):n(nn),A(aa),lf(mode=="LF4") {
  o=max(1,n/3);k=o;l=n+4;o2=max(1,o/2);S=pw(A,k);C=pw(n,k);
  T[0]=o+2+k;T[1]=l;T[2]=l+1;tail=3*l+3-T[0]-T[1]-T[2];
  for(int a=0;a<A;a++)bank.push_back(n>=2*A?2*a:n*a/A);
  acts.resize(A);
  for(int a=0;a<A;a++) {
   auto add=[&](vector<int> p){for(int r:bank)if((p[r]+1)%n==bank[a])return;acts[a].push_back(p);};
   vector<int> id(n);iota(id.begin(),id.end(),0);add(id);
   for(int x=0;x<n;x++)for(int y=x+1;y<n;y++)for(int z=y+1;z<n;z++) {
    auto p=id;p[x]=y;p[y]=z;p[z]=x;add(p);p=id;p[x]=z;p[z]=y;p[y]=x;add(p);
   }
  }
 }
 vector<vector<int>> keys(){vector<vector<int>> out;vector<int> ix(A);auto rec=[&](auto&&self,int a)->void{if(a==A){out.push_back(ix);return;}for(int j=0;j<(int)acts[a].size();j++){ix[a]=j;self(self,a+1);}};rec(rec,0);return out;}
 vector<int> word(int code,int len){vector<int>w(len);for(int i=len-1;i>=0;i--){w[i]=code%A;code/=A;}return w;}
 int slice(const vector<int>&w,int i,int len,int base){int z=0;while(len--)z=z*base+w[i++];return z;}
 vector<int> forward(const vector<int>&w,const vector<int>&ix,bool scatter=false){
  vector<int>d(n);iota(d.begin(),d.end(),0);vector<int>ct;int prev=-1,f=0;while(find(bank.begin(),bank.end(),f)!=bank.end())f++;
  for(int t=0;t<(int)w.size();t++){
   int hs=0;for(int j=max(0,t-3);j<t;j++)hs+=w[j];int z=lf?(hs-w[t]+A*3)%A:w[t];int r=bank[z];
   int card=scatter?int(find(d.begin(),d.end(),r)-d.begin()):d[r];
   if(card==prev){r=f;card=scatter?int(find(d.begin(),d.end(),r)-d.begin()):d[r];}
   ct.push_back(card);prev=card;auto &act=acts[w[t]][ix[w[t]]];vector<int>q(n);
   if(!scatter){for(int x=0;x<n;x++)q[x]=d[(act[x]+1)%n];}
   else {vector<int>inv(n);for(int x=0;x<n;x++)inv[act[x]]=x;for(int c=0;c<n;c++)q[c]=inv[(d[c]-1+n)%n];}
   d=q;
  }return ct;
 }
 vector<Row> rows(int b,const vector<int>&ix,bool scatter=false){
  // Prefix automaton: compute each transition once, rather than replaying whole words.
  if(n>15||T[b]>30)throw runtime_error("automaton dimension");
  vector<Row> out;out.reserve(pw(A,T[b]));int decks[32][16],w[32],ct[32],hs[32]={0},inv[8][16];
  for(int x=0;x<n;x++)decks[0][x]=x;
  for(int a=0;a<A;a++)for(int x=0;x<n;x++)inv[a][acts[a][ix[a]][x]]=x;
  int fallback=0;while(find(bank.begin(),bank.end(),fallback)!=bank.end())fallback++;
  auto sl=[](int *x,int i,int len,int base){int z=0;while(len--)z=z*base+x[i++];return z;};
  auto dfs=[&](auto&&self,int t,int code)->void{
   if(t==T[b]){
    int i=o+2+b;Row r{code,sl(w,0,o,A),sl(w,0,o2,A),w[b==2?o2:o],sl(w,i,k,A),0,sl(ct,i,k,n),0};
    if(b){r.v=sl(w,T[b]-k,k,A);r.d=sl(ct,T[b]-k,k,n);}out.push_back(r);return;
   }
   for(int a=0;a<A;a++){
    w[t]=a;int z=lf?(hs[t]-a+A*3)%A:a;int r=bank[z],c;
    if(scatter){c=0;while(decks[t][c]!=r)c++;}else c=decks[t][r];
    if(t&&c==ct[t-1]){r=fallback;if(scatter){c=0;while(decks[t][c]!=r)c++;}else c=decks[t][r];}
    ct[t]=c;hs[t+1]=hs[t]+a-(t>=3?w[t-3]:0);
    if(!scatter)for(int x=0;x<n;x++)decks[t+1][x]=decks[t][(acts[a][ix[a]][x]+1)%n];
    else for(int c=0;c<n;c++)decks[t+1][c]=inv[a][(decks[t][c]-1+n)%n];
    self(self,t+1,code*A+a);
   }
  };dfs(dfs,0,0);return out;
 }
 vector<Row> full_replay_rows(int b,const vector<int>&ix){
  // Audit path: independently replay each complete word in physical card locations.
  vector<Row> out;
  for(int code=0;code<pw(A,T[b]);code++){
   auto w=word(code,T[b]);auto ct=forward(w,ix,true);int i=o+2+b;
   Row r{code,slice(w,0,o,A),slice(w,0,o2,A),w[b==2?o2:o],slice(w,i,k,A),0,slice(ct,i,k,n),0};
   if(b){r.v=slice(w,T[b]-k,k,A);r.d=slice(ct,T[b]-k,k,n);}out.push_back(r);
  }return out;
 }
};
struct Table {
 Model &m;vector<int> ix;vector<Row> r0;vector<vector<Row>> r1,r2;vector<U> tab,w0;U total=0;vector<U> coord;
 size_t idx(int q,int s,int v,int div,int c,int d)const{return (((((size_t(q)*m.S+s)*m.S+v)*m.A+div)*(m.C+1)+c)*(m.C+1)+d);}
 Table(Model& mm,vector<int> ii):m(mm),ix(ii){
  r0=m.rows(0,ix);r1.resize(pw(m.A,m.o)*m.S);r2.resize(pw(m.A,m.o2)*m.S*m.S);coord.resize(m.A);
  tab.resize(size_t(pw(m.A,m.o2))*m.S*m.S*m.A*(m.C+1)*(m.C+1));
  for(auto r:m.rows(1,ix))r1[r.p*m.S+r.s].push_back(r);
  for(auto r:m.rows(2,ix)){
   r2[(r.q*m.S+r.s)*m.S+r.v].push_back(r);
   for(auto cd: {pair<int,int>{r.c,r.d},{r.c,m.C},{m.C,r.d},{m.C,m.C}})tab[idx(r.q,r.s,r.v,r.div,cd.first,cd.second)]++;
  }
  for(auto a:r0){U x=0;auto w=m.word(a.code,m.T[0]);for(auto b:r1[a.p*m.S+a.s])if(a.div!=b.div&&a.c!=b.c)x+=query(a,b,w[m.o2]);w0.push_back(x);total+=x;coord[w[0]]+=x;}
 }
 U query(const Row&a,const Row&b,int bad)const{U ans=0;for(int z=0;z<m.A;z++)if(z!=bad){
  auto at=[&](int c,int d){return tab[idx(a.q,a.s,b.v,z,c,d)];};
  // signed intermediates avoid unsigned underflow in inclusion/exclusion.
  ans+=at(m.C,m.C)-at(a.c,m.C)-at(m.C,b.d)+at(a.c,b.d);
 }return ans;}
 template<class R> vector<vector<int>> draw(R&rng){
  if(!total)throw runtime_error("EMPTY_CONDITIONED_KEY");
  U t=uniform_int_distribution<U>(0,total-1)(rng);int ai=0;while(t>=w0[ai])t-=w0[ai++];auto a=r0[ai];auto wa=m.word(a.code,m.T[0]);
  U wbtotal=w0[ai];t=uniform_int_distribution<U>(0,wbtotal-1)(rng);Row b{};bool got=false;
  for(auto x:r1[a.p*m.S+a.s])if(a.div!=x.div&&a.c!=x.c){U q=query(a,x,wa[m.o2]);if(t<q){b=x;got=true;break;}t-=q;}if(!got)throw runtime_error("backward b1");
  U v=query(a,b,wa[m.o2]);t=uniform_int_distribution<U>(0,v-1)(rng);Row c{};got=false;
  for(auto x:r2[(a.q*m.S+a.s)*m.S+b.v])if(x.div!=wa[m.o2]&&x.c!=a.c&&x.d!=b.d){if(t==0){c=x;got=true;break;}t--;}if(!got)throw runtime_error("backward b2");
  vector<vector<int>> w={wa,m.word(b.code,m.T[1]),m.word(c.code,m.T[2])};for(int j=0;j<3;j++)while((int)w[j].size()<m.l+j)w[j].push_back(uniform_int_distribution<int>(0,m.A-1)(rng));return w;
 }
};
U brute(Model&m,const vector<int>&ix,bool full_replay=false){
 // Direct traversal of all free prefix assignments; no marginal table or inclusion/exclusion.
 auto a=full_replay?m.full_replay_rows(0,ix):m.rows(0,ix,true);
 auto b=full_replay?m.full_replay_rows(1,ix):m.rows(1,ix,true);
 auto c=full_replay?m.full_replay_rows(2,ix):m.rows(2,ix,true);vector<vector<Row>>bb(pw(m.A,m.o)*m.S),cc(pw(m.A,m.o2)*m.S*m.S);
 for(auto x:b)bb[x.p*m.S+x.s].push_back(x);for(auto x:c)cc[(x.q*m.S+x.s)*m.S+x.v].push_back(x);U count=0;
 for(auto x:a){auto w=m.word(x.code,m.T[0]);for(auto y:bb[x.p*m.S+x.s])if(x.div!=y.div)for(auto z:cc[(x.q*m.S+x.s)*m.S+y.v]){
  if(z.div==w[m.o2])continue;if(x.c!=y.c&&x.c!=z.c&&y.d!=z.d)count++;
 }}return count;
}
int main(int argc,char**argv){try{
 string command=argv[1];int n=stoi(argv[2]),A=stoi(argv[3]);string mode=argv[4];Model m(n,A,mode);auto keys=m.keys();
 if(command=="weights"||command=="brute"||command=="audit"){
  for(int j=0;j<(int)keys.size();j++){Table t(m,keys[j]);U z=t.total;if(command!="weights"){U q=brute(m,keys[j],command=="audit");if(q!=z)throw runtime_error("BRUTE_MISMATCH");}
   cout<<j<<' '<<z;for(auto x:t.coord)cout<<' '<<x;cout<<'\n';if(j%100==0)cerr<<j+1<<'/'<<keys.size()<<'\n';
  }
 }else if(command=="fixed"){
  vector<int> ix;for(int a=0;a<A;a++)ix.push_back(stoi(argv[5+a]));Table t(m,ix);cout<<t.total<<'\n';
 }else if(command=="draw"){
  U seed=stoull(argv[5]);int draws=stoi(argv[6]);ifstream f(argv[7]);vector<U>weights(keys.size());int id;U weight;vector<U>coords(A);while(f>>id>>weight){weights[id]=weight;for(auto &x:coords)f>>x;}vector<U>cumul;U total=0;for(U x:weights){total+=x;cumul.push_back(total);}if(!total)throw runtime_error("EMPTY_JOINT_LAW");
  mt19937_64 rng(seed);vector<vector<int>>jobs(keys.size());for(int i=0;i<draws;i++){U v=uniform_int_distribution<U>(0,total-1)(rng);int id=upper_bound(cumul.begin(),cumul.end(),v)-cumul.begin();jobs[id].push_back(i);}
  for(int j=0;j<(int)keys.size();j++)if(!jobs[j].empty()){
   Table t(m,keys[j]);if(t.total!=weights[j])throw runtime_error("WEIGHT_REPLAY_MISMATCH");
   for(int drawid:jobs[j]){auto w=t.draw(rng);vector<int>deck(n);iota(deck.begin(),deck.end(),0);shuffle(deck.begin(),deck.end(),rng);cout<<drawid<<' '<<j;for(int x:deck)cout<<' '<<x;for(auto &row:w)for(int x:row)cout<<' '<<x;cout<<'\n';}
  }
 }else throw runtime_error("bad command");
 }catch(const exception&e){cerr<<e.what()<<'\n';return 1;} }
