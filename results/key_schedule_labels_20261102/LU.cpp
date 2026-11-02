// Known-action, unknown initial-label permutation solver. No source or language inputs.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using Mask=__uint128_t;
Mask bit(int p){return Mask(1)<<p;}
int first(Mask x){return (uint64_t)x?__builtin_ctzll((uint64_t)x):64+__builtin_ctzll((uint64_t)(x>>64));}
int countbits(Mask x){return __builtin_popcountll((uint64_t)x)+__builtin_popcountll((uint64_t)(x>>64));}
bool one(Mask x){return x&&!(x&(x-1));}
struct State {vector<Mask> dom;vector<vector<int>> plain,perm;};
struct Solver{
 int N,A,B;double cap;bool enumerate=false,timeout=false;Mask all,bankmask;
 vector<int> bank,bi,T;vector<vector<int>> cipher;
 vector<Mask> fwild,bwild;vector<vector<int>> forward,backward;
 vector<int> selectedD;vector<vector<int>> selected,best;vector<vector<int>> allD;
 uint64_t nodes=0,cuts=0,conflicts=0,witnesses=0,pathpasses=0,branches=0;int deepest=0,decisiondepth=0;
 chrono::steady_clock::time_point start;
 double elapsed(){return chrono::duration<double>(chrono::steady_clock::now()-start).count();}
 bool narrow(State&s,int c,Mask m){m&=s.dom[c];if(!m)return false;if(m!=s.dom[c]){cuts+=countbits(s.dom[c])-countbits(m);s.dom[c]=m;}return true;}
 bool matching(const State&s){
  vector<int> at(N,-1);vector<int> order(N);iota(order.begin(),order.end(),0);
  sort(order.begin(),order.end(),[&](int c,int d){return countbits(s.dom[c])<countbits(s.dom[d]);});
  for(int c:order){vector<bool> seen(N,false);if(!augment(c,s,at,seen))return false;}return true;
 }
 bool augment(int c,const State&s,vector<int>&at,vector<bool>&seen){
  Mask m=s.dom[c];while(m){int p=first(m);m&=m-1;if(seen[p])continue;seen[p]=true;
   if(at[p]<0||augment(at[p],s,at,seen)){at[p]=c;return true;}}
  return false;
 }
 bool alldiff(State&s){
  bool changed=true;while(changed){changed=false;Mask used=0;
   for(int c=0;c<N;c++)if(one(s.dom[c])){if(used&s.dom[c])return false;used|=s.dom[c];}
   for(int c=0;c<N;c++)if(!one(s.dom[c])){Mask m=s.dom[c]&~used;if(!m)return false;if(m!=s.dom[c]){cuts+=countbits(s.dom[c])-countbits(m);s.dom[c]=m;changed=true;}}
   for(int p=0;p<N;p++){int only=-1;for(int c=0;c<N;c++)if(s.dom[c]&bit(p)){if(only>=0){only=-2;break;}only=c;}if(only==-1)return false;
    if(only>=0&&!one(s.dom[only])){cuts+=countbits(s.dom[only])-1;s.dom[only]=bit(p);changed=true;}}
  }return matching(s);
 }
 Mask back(Mask m,int a){
  if(a==-2)return ((m<<1)&all)|(m>>(N-1));
  Mask out=0;while(m){int p=first(m);m&=m-1;out|=a<0?bwild[p]:bit(backward[a][p]);}return out;
 }
 bool paths(State&s){
  pathpasses++;
  // Backward occurrence paths, exactly the bank-site relaxation used by PI.
  // Actions following the decoded prefix are supplied, then unioned while their driving letters are unknown.
  for(int b=0;b<B;b++){
   int len=cipher[b].size(),known=s.plain[b].size();vector<int> acts(len,-2);vector<Mask> obs(len,bankmask);
   for(int t=3;t<len;t++)acts[t]=t-3<known?s.plain[b][t-3]:-1;
   for(int t=0;t<known;t++){int sh=0;for(int j=max(0,t-3);j<t;j++)sh+=s.plain[b][j]+1;obs[t]=bit(bank[(s.plain[b][t]+sh)%A]);}
   vector<vector<int>> seen(N);for(int t=0;t<len;t++)seen[cipher[b][t]].push_back(t);
   for(int c=0;c<N;c++)if(!seen[c].empty()){
    int t=seen[c].back();Mask m=obs[t];int oi=(int)seen[c].size()-2;
    for(t--;t>=0;t--){m=back(m,acts[t]);if(oi>=0&&seen[c][oi]==t){m&=obs[t];oi--;}if(!m)return false;}
    if(!narrow(s,c,m))return false;
   }
  }return true;
 }
 int propagate(State&s,int &choice){
  uint64_t oldcuts;int oldlen;
  do{
   oldcuts=cuts;oldlen=0;for(auto&v:s.plain)oldlen+=v.size();
   if(!alldiff(s))return -1;
   bool changed=true;while(changed){changed=false;
    for(int b=0;b<B;b++){
     int t=s.plain[b].size();if(t==(int)cipher[b].size())continue;int c=cipher[b][t];Mask possible=0;
     for(int p:bank)possible|=bit(s.perm[b][p]);
     if(!narrow(s,c,possible))return -1;
     if(one(s.dom[c])){
      int original=first(s.dom[c]),site=find(s.perm[b].begin(),s.perm[b].end(),original)-s.perm[b].begin();if(bi[site]<0)return -1;
      int sh=0;for(int j=max(0,t-3);j<t;j++)sh+=s.plain[b][j]+1;int a=(bi[site]-sh)%A;if(a<0)a+=A;s.plain[b].push_back(a);
      vector<int> next(N);for(int p=0;p<N;p++)next[p]=s.perm[b][((t>=3?T[s.plain[b][t-3]*N+p]:p)+1)%N];s.perm[b]=move(next);changed=true;
     }
    }
   }
   int traced=0;for(auto&v:s.plain)traced+=v.size();if(traced>deepest){deepest=traced;best=s.plain;}
   if(!paths(s))return -1;
   int nowlen=0;for(auto&v:s.plain)nowlen+=v.size();if(cuts==oldcuts&&oldlen==nowlen)break;
  }while(true);
  choice=-1;int bestsize=N+1;
  for(int b=0;b<B;b++){int t=s.plain[b].size();if(t==(int)cipher[b].size())continue;int c=cipher[b][t],sz=countbits(s.dom[c]);if(sz<bestsize){bestsize=sz;choice=c;}}
  if(choice<0)for(int c=0;c<N;c++)if(!one(s.dom[c])&&countbits(s.dom[c])<bestsize){bestsize=countbits(s.dom[c]);choice=c;}
  return choice<0?1:0;
 }
 bool dfs(State s,int depth){
  nodes++;if(elapsed()>=cap){timeout=true;return false;}decisiondepth=max(decisiondepth,depth);
  int c=-1;int status=propagate(s,c);if(status<0){conflicts++;return false;}
  if(status==1){
   vector<int>D(N);for(int f=0;f<N;f++)D[first(s.dom[f])]=f;witnesses++;
   if(selectedD.empty()){selectedD=D;selected=s.plain;}if(enumerate)allD.push_back(D);return !enumerate;
  }
  Mask m=s.dom[c];while(m){int p=first(m);m&=m-1;State child=s;child.dom[c]=bit(p);branches++;if(dfs(move(child),depth+1))return true;if(timeout)return false;}return false;
 }
 void solve(istream&in){
  int en;in>>N>>A>>B>>cap>>en;enumerate=en;all=(Mask(1)<<N)-1;bank.resize(A);bi.assign(N,-1);bankmask=0;
  for(int i=0;i<A;i++){in>>bank[i];bi[bank[i]]=i;bankmask|=bit(bank[i]);}
  vector<int>D(N);Mask available=all;State s;s.dom.assign(N,0);
  for(int p=0;p<N;p++){in>>D[p];if(D[p]>=0){s.dom[D[p]]=bit(p);available&=~bit(p);}}
  for(int c=0;c<N;c++)if(!s.dom[c])s.dom[c]=available;
  T.resize(A*N);for(int&v:T)in>>v;cipher.resize(B);for(auto&v:cipher){int len;in>>len;v.resize(len);for(int&c:v)in>>c;}
  s.plain.resize(B);best.resize(B);s.perm.assign(B,vector<int>(N));for(auto&v:s.perm)iota(v.begin(),v.end(),0);
  forward.assign(A,vector<int>(N));backward=forward;fwild.assign(N,0);bwild.assign(N,0);
  for(int a=0;a<A;a++)for(int p=0;p<N;p++){
   forward[a][p]=T[a*N+(p+N-1)%N];backward[a][p]=(T[a*N+p]+1)%N;
   fwild[p]|=bit(forward[a][p]);bwild[p]|=bit(backward[a][p]);
  }
  start=chrono::steady_clock::now();dfs(move(s),0);
 }
 void output(ostream&o){
  auto vec=[&](const vector<int>&v){o<<'[';for(size_t i=0;i<v.size();i++){if(i)o<<',';o<<v[i];}o<<']';};
  auto vv=[&](const vector<vector<int>>&v){o<<'[';for(size_t i=0;i<v.size();i++){if(i)o<<',';vec(v[i]);}o<<']';};
  o<<"{\"status\":\""<<(timeout?"UNKNOWN":witnesses?"SAT":"UNSAT")<<"\",\"nodes\":"<<nodes<<",\"seconds\":"<<elapsed()<<",\"deepest\":"<<deepest<<",\"decision_depth\":"<<decisiondepth<<",\"witnesses\":"<<witnesses<<",\"cuts\":"<<cuts<<",\"path_passes\":"<<pathpasses<<",\"conflicts\":"<<conflicts<<",\"branches\":"<<branches<<",\"D\":";vec(selectedD);o<<",\"plaintext\":";vv(selectedD.empty()?best:selected);o<<",\"all_D\":";vv(allD);o<<"}\n";
 }
};
int main(int argc,char**argv){if(argc!=3)return 2;ifstream in(argv[1]);ofstream out(argv[2]);Solver s;s.solve(in);s.output(out);return 0;}
