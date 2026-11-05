// Independent exact glyph embedding census for finite puzzle machines.
// Written from the transition definitions; no historical search is included.
#include <algorithm>
#include <chrono>
#include <functional>
#include <iostream>
#include <numeric>
#include <set>
#include <utility>
#include <vector>
using Mask=unsigned __int128;
int pop(Mask x){return __builtin_popcountll((unsigned long long)x)+__builtin_popcountll((unsigned long long)(x>>64));}
int low(Mask x){return (unsigned long long)x?__builtin_ctzll((unsigned long long)x):64+__builtin_ctzll((unsigned long long)(x>>64));}
struct Witness{int q;std::vector<int>inv,pt;};
int main(int argc,char**argv){
 if(argc!=2)return 2;double seconds=std::stod(argv[1]);int n,a,b;std::cin>>n>>a;
 if(n<2||n>100||a<1||a>=n)return 3;
 std::vector<std::vector<int>> next(n,std::vector<int>(a)),letter(n,std::vector<int>(n,-1));
 std::vector<Mask> forward(n),backward(n);
 for(int s=0;s<n;s++)for(int k=0;k<a;k++){
  int y;std::cin>>y;if(y<0||y>=n||letter[s][y]>=0)return 4;
  next[s][k]=y;letter[s][y]=k;forward[s]|=Mask(1)<<y;backward[y]|=Mask(1)<<s;
 }
 std::cin>>b;std::vector<std::vector<int>>ct(b);std::vector<int>active(n);
 std::set<std::pair<int,int>>pairs;
 for(auto&r:ct){int len;std::cin>>len;r.resize(len);int p=n;for(int&y:r){std::cin>>y;if(y<0||y>=n)return 5;active[y]=1;pairs.emplace(p,y);p=y;}}
 if(!std::cin)return 6;
 std::vector<std::pair<int,int>>arcs(pairs.begin(),pairs.end());
 std::vector<std::set<int>>out(n),in(n);
 for(auto [p,y]:arcs)if(p<n){out[p].insert(y);in[y].insert(p);}
 const Mask all=(Mask(1)<<n)-1;
 std::vector<Mask>root(n+1,all);
 for(int g=0;g<n;g++)if(active[g]){
  root[g]=0;for(int s=0;s<n;s++)if(out[g].size()<=size_t(pop(forward[s]))&&in[g].size()<=size_t(pop(backward[s])))root[g]|=Mask(1)<<s;
 }
 auto tick=std::chrono::steady_clock::now();bool capped=false;unsigned long long nodes=0,matches=0,embeddings=0;
 auto expired=[&](){if(std::chrono::duration<double>(std::chrono::steady_clock::now()-tick).count()>=seconds)capped=true;return capped;};
 std::set<std::vector<int>>texts;std::vector<Witness>witness;
 auto reduce=[&](std::vector<Mask>&d)->bool{
  bool changed=true;
  while(changed){
   changed=false;Mask fixed=0;
   for(int g=0;g<n;g++)if(active[g]){
    if(!d[g])return false;
    if(pop(d[g])==1){if(fixed&d[g])return false;fixed|=d[g];}
   }
   for(int g=0;g<n;g++)if(active[g]&&pop(d[g])>1){Mask v=d[g]&~fixed;if(!v)return false;if(v!=d[g]){d[g]=v;changed=true;}}
   for(auto [p,y]:arcs){
    Mask x=d[p],keepx=0,keepy=0;
    while(x){int s=low(x);x&=x-1;Mask z=forward[s]&d[y];if(p==y)z&=Mask(1)<<s;if(z){keepx|=Mask(1)<<s;keepy|=z;}}
    if(!keepx||!keepy)return false;
    if(keepx!=d[p]){d[p]=keepx;changed=true;}
    if(keepy!=d[y]){d[y]=keepy;changed=true;}
   }
   if(expired())return false;
  }
  // Bipartite augmenting paths are an exact Hall feasibility test.
  matches++;std::vector<int>owner(n,-1),order;
  for(int g=0;g<n;g++)if(active[g])order.push_back(g);
  std::stable_sort(order.begin(),order.end(),[&](int x,int y){return pop(d[x])<pop(d[y]);});
  std::function<bool(int,Mask&)>augment=[&](int g,Mask&visited){
   Mask values=d[g]&~visited;
   while(values){int s=low(values);values&=values-1;if(visited&(Mask(1)<<s))continue;visited|=Mask(1)<<s;
    if(owner[s]<0||augment(owner[s],visited)){owner[s]=g;return true;}}
   return false;
  };
  for(int g:order){Mask v=0;if(!augment(g,v))return false;}
  return true;
 };
 std::function<void(std::vector<Mask>)>walk=[&](std::vector<Mask>d){
  if(expired())return;nodes++;if(!reduce(d))return;
  int pick=-1;for(int g=0;g<n;g++)if(active[g]&&pop(d[g])>1&&(pick<0||pop(d[g])<pop(d[pick])||(pop(d[g])==pop(d[pick])&&out[g].size()+in[g].size()>out[pick].size()+in[pick].size())))pick=g;
  if(pick>=0){Mask choices=d[pick];while(choices&&!expired()){int s=low(choices);choices&=choices-1;auto child=d;child[pick]=Mask(1)<<s;walk(std::move(child));}return;}
  embeddings++;std::vector<int>inv(n);Mask taken=0;
  for(int g=0;g<n;g++)if(active[g]){inv[g]=low(d[g]);taken|=d[g];}
  for(int g=0;g<n;g++)if(!active[g]){inv[g]=low(all&~taken);taken|=Mask(1)<<inv[g];}
  Mask qs=d[n];while(qs){int q=low(qs);qs&=qs-1;std::vector<int>pt;
   for(auto&r:ct){int s=q;for(int g:r){int t=inv[g],k=letter[s][t];if(k<0)return;pt.push_back(k);s=t;}}
   if(texts.insert(pt).second)witness.push_back({q,inv,pt});
  }
 };
 walk(root);
 std::cout<<"{\"status\":\""<<(capped?"REPLAY_CAPPED":"COMPLETE")<<"\",\"nodes\":"<<nodes<<",\"hall_checks\":"<<matches<<",\"embeddings\":"<<embeddings<<",\"witnesses\":[";
 auto array=[](const std::vector<int>&v){std::cout<<"[";for(size_t j=0;j<v.size();j++){if(j)std::cout<<",";std::cout<<v[j];}std::cout<<"]";};
 for(size_t j=0;j<witness.size();j++){if(j)std::cout<<",";auto&w=witness[j];std::cout<<"{\"q\":"<<w.q<<",\"inverse\":";array(w.inv);std::cout<<",\"flat\":";array(w.pt);std::cout<<"}";}
 std::cout<<"]}\n";
}
