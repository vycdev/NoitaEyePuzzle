// Outgoing-star exact puzzle class census. No prose enters legality or search.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <functional>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <string>
#include <vector>
using namespace std;using Bits=__uint128_t;
int N,A,V,RESET;double CAP;int LIMIT;bool timed=false,overflow=false;uint64_t nodes=0,candidates=0,hallCalls=0,leaves=0,duplicates=0;int maxDepth=0,minOpen=1000,lastDepth=0,lastOpen=0;chrono::steady_clock::time_point started;
int pop(Bits b){return __builtin_popcountll((uint64_t)b)+__builtin_popcountll((uint64_t)(b>>64));}
int low(Bits b){uint64_t l=b;return l?__builtin_ctzll(l):64+__builtin_ctzll((uint64_t)(b>>64));}
int inv(int h){for(int k=1;k<N;k++)if(k*h%N==1)return k;return -1;}
bool expired(){if(chrono::duration<double>(chrono::steady_clock::now()-started).count()>=CAP)timed=true;return timed||overflow;}
using Domain=vector<vector<Bits>>; // per glyph, per physical state: possible reciprocal steps h
vector<int>labels;vector<vector<int>>out,ct;vector<vector<Bits>>row,reverseH;vector<vector<bool>>mutual;
vector<Bits>coords(const Domain&d){vector<Bits>p(V);for(int u=0;u<V;u++)for(int s=0;s<N;s++)if(d[u][s])p[u]|=Bits(1)<<s;return p;}
bool match(const vector<Bits>&sets){hallCalls++;vector<int>owner(N,-1),order(sets.size());iota(order.begin(),order.end(),0);sort(order.begin(),order.end(),[&](int a,int b){return pop(sets[a])<pop(sets[b]);});function<bool(int,Bits&)>aug=[&](int u,Bits&seen){for(Bits z=sets[u]&~seen;z;z&=z-1){int x=low(z);seen|=Bits(1)<<x;if(owner[x]<0||aug(owner[x],seen)){owner[x]=u;return true;}}return false;};for(int u:order){Bits seen=0;if(!aug(u,seen))return false;}return true;}
bool propagate(Domain&d){bool changed=true;while(changed){if(expired())return false;changed=false;auto p=coords(d);Bits used=0;for(int u=0;u<RESET;u++){if(!p[u])return false;if(pop(p[u])==1){if(used&p[u])return false;used|=p[u];}}if(!p[RESET])return false;
 for(int u=0;u<RESET;u++)if(pop(p[u])>1)for(Bits z=p[u]&used;z;z&=z-1){d[u][low(z)]=0;changed=true;}
 if(changed){p=coords(d);for(auto b:p)if(!b)return false;}
 // Reset can share any glyph state, but must then share its one physical step.
 for(int s=0;s<N;s++)if(d[RESET][s]){Bits h=d[RESET][s];for(int u=0;u<RESET;u++)if(p[u]==(Bits(1)<<s))h&=d[u][s];if(h!=d[RESET][s]){d[RESET][s]=h;changed=true;}}
 if(pop(p[RESET])==1){int s=low(p[RESET]);for(int u=0;u<RESET;u++)if(d[u][s]){Bits h=d[u][s]&d[RESET][s];if(h!=d[u][s]){d[u][s]=h;changed=true;}}}
 p=coords(d);for(auto b:p)if(!b)return false;
 for(int u=0;u<V;u++)if(!out[u].empty()){
  vector<Bits>supported(out[u].size(),0);bool viable=false;
  for(Bits z=p[u];z;z&=z-1){int s=low(z);Bits keep=0;for(Bits hb=d[u][s];hb;hb&=hb-1){int h=low(hb);candidates++;if((candidates&4095)==0&&expired())return false;vector<Bits>sets;sets.reserve(out[u].size());Bits all=0;bool ok=true;for(int v:out[u]){Bits t=p[v]&row[s][h];if(v==u)t=0;if(mutual[u][v])for(Bits ts=t;ts;ts&=ts-1){int y=low(ts);if(!(d[v][y]&reverseH[y][s]))t&=~(Bits(1)<<y);}if(!t){ok=false;break;}sets.push_back(t);all|=t;}if(!ok||pop(all)<(int)sets.size())continue;
   // Out-star all-different is equivalently all-different source ranks k.
   if(sets.size()>1&&!match(sets))continue;
   keep|=Bits(1)<<h;viable=true;for(size_t j=0;j<sets.size();j++)supported[j]|=sets[j];
  }if(keep!=d[u][s]){d[u][s]=keep;changed=true;}}
  if(!viable)return false;
  // Reverse support carries every out-star restriction into all its in-stars.
  for(size_t j=0;j<out[u].size();j++){int v=out[u][j];for(Bits z=p[v]&~supported[j];z;z&=z-1){d[v][low(z)]=0;changed=true;}}
 }
 }return true;}
set<vector<int>>seen;vector<string>solutions;
void save(const Domain&d){auto p=coords(d);int q=low(p[RESET]),hr=low(d[RESET][q]);vector<int>pos(N,-1),hs(N,1),sig(N,-1);for(int u=0;u<RESET;u++){int s=low(p[u]);pos[labels[u]]=s;sig[s]=labels[u];if(!out[u].empty())hs[s]=low(d[u][s]);}hs[q]=hr;vector<int>unused;for(int y=0;y<N;y++)if(pos[y]<0)unused.push_back(y);int j=0;for(int s=0;s<N;s++)if(sig[s]<0)sig[s]=unused[j++];vector<vector<int>>pt;vector<int>flat;for(auto&r:ct){int s=q;vector<int>pr;for(int y:r){int t=pos[y],k=((t-s+N)*hs[s])%N;if(k<1||k>A){cerr<<"bad completion\n";exit(2);}pr.push_back(k-1);flat.push_back(k-1);s=t;}pt.push_back(pr);}if(!seen.insert(flat).second){duplicates++;return;}if((int)solutions.size()>=LIMIT){overflow=true;return;}string st="{\"key\":"+to_string(q)+",\"naming\":[";for(int s=0;s<N;s++){if(s)st+=",";st+=to_string(sig[s]);}st+="],\"c\":[";for(int s=0;s<N;s++){if(s)st+=",";st+=to_string(inv(hs[s]));}st+="],\"text\":[";for(size_t i=0;i<pt.size();i++){if(i)st+=",";st+="[";for(size_t j=0;j<pt[i].size();j++){if(j)st+=",";st+=to_string(pt[i][j]);}st+="]";}st+="]}";solutions.push_back(move(st));}
void dfs(Domain d,int depth){nodes++;if(expired())return;lastDepth=depth;maxDepth=max(maxDepth,depth);if(!propagate(d))return;auto p=coords(d);int open=0;for(int u=0;u<RESET;u++)open+=pop(p[u])>1;lastOpen=open;minOpen=min(minOpen,open);
 vector<Bits>sets(p.begin(),p.begin()+RESET);if(!match(sets))return;
 int v=-1,bestStar=-1,bestCount=100000;for(int u=0;u<V;u++){int count=0;for(int s=0;s<N;s++)count+=pop(d[u][s]);bool needs=pop(p[u])>1||(!out[u].empty()&&count>1);if(!needs)continue;int degree=out[u].size();if(degree>bestStar||(degree==bestStar&&count<bestCount)){v=u;bestStar=degree;bestCount=count;}}
 if(v<0){leaves++;save(d);return;}
 // Largest whole out-star first; a branch fixes both source state and step.
 for(int s=0;s<N&&!expired();s++)if(d[v][s]){
  if(out[v].empty()){auto next=d;for(int t=0;t<N;t++)if(t!=s)next[v][t]=0;dfs(move(next),depth+1);}
  else for(Bits z=d[v][s];z&&!expired();z&=z-1){int h=low(z);auto next=d;fill(next[v].begin(),next[v].end(),0);next[v][s]=Bits(1)<<h;dfs(move(next),depth+1);}
 }
}
int main(int argc,char**argv){string arm=argv[1];N=atoi(argv[2]);A=atoi(argv[3]);CAP=atof(argv[4]);LIMIT=atoi(argv[5]);bool gauge=argc<7||atoi(argv[6]);started=chrono::steady_clock::now();vector<int>fixedh;if(arm=="FIXED"){fixedh.resize(N);for(int&h:fixedh)cin>>h;gauge=false;}int B;cin>>B;ct.resize(B);set<int>ls;for(auto&r:ct){int len;cin>>len;r.resize(len);for(int&y:r){cin>>y;ls.insert(y);}}labels.assign(ls.begin(),ls.end());RESET=labels.size();V=RESET+1;vector<int>idx(N,-1);for(int i=0;i<RESET;i++)idx[labels[i]]=i;vector<set<int>>edges(V);for(auto&r:ct){if(!r.empty())edges[RESET].insert(idx[r[0]]);for(size_t j=1;j<r.size();j++)edges[idx[r[j-1]]].insert(idx[r[j]]);}out.resize(V);for(int u=0;u<V;u++)out[u].assign(edges[u].begin(),edges[u].end());
 Bits allh=0;for(int h=1;h<N;h++)if(gcd(h,N)==1&&(arm=="C82"||arm=="FIXED"||h<=A))allh|=Bits(1)<<h;row.assign(N,vector<Bits>(N));for(int s=0;s<N;s++)for(Bits z=allh;z;z&=z-1){int h=low(z),c=inv(h);for(int k=1;k<=A;k++)row[s][h]|=Bits(1)<<((s+k*c)%N);}
 reverseH.assign(N,vector<Bits>(N));for(int s=0;s<N;s++)for(Bits z=allh;z;z&=z-1){int h=low(z);for(Bits b=row[s][h];b;b&=b-1)reverseH[s][low(b)]|=Bits(1)<<h;}mutual.assign(V,vector<bool>(V));for(int u=0;u<RESET;u++)for(int v:out[u])mutual[u][v]=edges[v].count(u);Domain d(V,vector<Bits>(N,allh));if(arm=="FIXED")for(int u=0;u<V;u++)for(int s=0;s<N;s++)d[u][s]=Bits(1)<<fixedh[s];bool possible=true;for(int u=0;u<RESET;u++)if(edges[u].count(u)||out[u].size()>(size_t)A)possible=false;
 if(gauge){int anchor=RESET;for(int u=0;u<RESET;u++)if(!out[u].empty()&&(anchor==RESET||out[u].size()>out[anchor].size()))anchor=u;if(anchor<RESET){for(int s=1;s<N;s++)d[anchor][s]=0;if(arm=="C82")d[anchor][0]=Bits(1)<<1;}}
 if(possible)dfs(d,0);
 cout<<"{\"status\":\""<<(timed?"UNRESOLVED_TIME":overflow?"UNRESOLVED_STORAGE":"COMPLETE")<<"\",\"nodes\":"<<nodes<<",\"star_candidates\":"<<candidates<<",\"hall_calls\":"<<hallCalls<<",\"leaves\":"<<leaves<<",\"duplicates\":"<<duplicates<<",\"max_depth\":"<<maxDepth<<",\"min_open_glyphs\":"<<(minOpen==1000?RESET:minOpen)<<",\"last_depth\":"<<lastDepth<<",\"last_open_glyphs\":"<<lastOpen<<",\"out_star_sizes\":[";for(int u=0;u<RESET;u++){if(u)cout<<',';cout<<out[u].size();}cout<<"],\"witnesses\":[";for(size_t i=0;i<solutions.size();i++){if(i)cout<<',';cout<<solutions[i];}cout<<"]}\n";
}
