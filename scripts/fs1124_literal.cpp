// Independently written finite literal coordinate enumeration for puzzle facts; owned1124 copy.
// A permitted edge is constructed by walking public source steps forward and
// applying both forward charts. No inverse-chart decoder or production graph.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <functional>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <vector>
using Mask=__uint128_t;
int cardinality(Mask x){return __builtin_popcountll((uint64_t)x)+__builtin_popcountll((uint64_t)(x>>64));}
int first(Mask x){return (uint64_t)x?__builtin_ctzll((uint64_t)x):64+__builtin_ctzll((uint64_t)(x>>64));}
struct Relation{int a,b;std::vector<Mask>rows;};
int main(int argc,char**argv){
 double seconds=atof(argv[1]);int n,k,bodyCount;std::cin>>n>>k>>bodyCount;std::vector<int>step(k);for(int&x:step)std::cin>>x;
 std::vector<std::vector<int>>chart(bodyCount,std::vector<int>(n));for(auto&row:chart)for(int&x:row)std::cin>>x;
 int factCount;std::cin>>factCount;std::vector<std::array<int,4>>facts(factCount);std::set<int>symbols;
 for(auto&f:facts){for(int&x:f)std::cin>>x;symbols.insert(f[0]);symbols.insert(f[1]);}
 std::vector<int>glyph(symbols.begin(),symbols.end());int m=glyph.size();std::map<int,int>index;for(int i=0;i<m;i++)index[glyph[i]]=i;
 Mask all=(Mask(1)<<n)-1;std::vector<Mask>domain(m,all);std::map<std::pair<int,int>,std::vector<Mask>>tables;
 for(auto f:facts){int u=index[f[0]],v=index[f[1]];std::vector<Mask>forward(n),backward(n);
  for(int state=0;state<n;state++)for(int d:step){int target=state;for(int j=0;j<d;j++)target=(target+1)%n;
   int x=f[0]==n?state:chart[f[2]][state],y=chart[f[3]][target];
   if(u==v&&x!=y)continue;if(u!=v&&f[0]!=n&&f[1]!=n&&x==y)continue;
   forward[x]|=Mask(1)<<y;backward[y]|=Mask(1)<<x;
  }
  if(u==v){Mask ok=0;for(int x=0;x<n;x++)if(forward[x]&(Mask(1)<<x))ok|=Mask(1)<<x;domain[u]&=ok;continue;}
  for(auto entry:std::vector<std::pair<std::pair<int,int>,std::vector<Mask>>>{{{u,v},forward},{{v,u},backward}}){
   auto&old=tables[entry.first];if(old.empty())old=entry.second;else for(int x=0;x<n;x++)old[x]&=entry.second[x];
  }
 }
 std::vector<Relation>relations;std::vector<int>degree(m);
 for(auto entry:tables){relations.push_back({entry.first.first,entry.first.second,entry.second});degree[entry.first.first]++;}
 auto began=std::chrono::steady_clock::now();bool capped=false;uint64_t nodes=0,complete=0;std::vector<int>answer;
 auto injective_possible=[&](const std::vector<Mask>&d){
  std::vector<int>owner(n,-1),order;for(int i=0;i<m;i++)if(glyph[i]!=n)order.push_back(i);
  std::sort(order.begin(),order.end(),[&](int a,int b){return cardinality(d[a])<cardinality(d[b]);});
  std::function<bool(int,std::vector<bool>&)>augment=[&](int a,std::vector<bool>&used){
   Mask choices=d[a];while(choices){int x=first(choices);choices&=choices-1;if(used[x])continue;used[x]=true;
    if(owner[x]<0||augment(owner[x],used)){owner[x]=a;return true;}}
   return false;};
  for(int a:order){std::vector<bool>used(n);if(!augment(a,used))return false;}return true;};
 std::function<bool(std::vector<Mask>,int)>enumerate=[&](std::vector<Mask>d,int depth){
  nodes++;if(std::chrono::duration<double>(std::chrono::steady_clock::now()-began).count()>seconds){capped=true;return false;}
  bool changed=true;while(changed){changed=false;Mask fixed=0;
   for(int a=0;a<m;a++){if(!d[a])return false;if(glyph[a]!=n&&cardinality(d[a])==1){if(fixed&d[a])return false;fixed|=d[a];}}
   for(int a=0;a<m;a++)if(glyph[a]!=n&&cardinality(d[a])>1){Mask reduced=d[a]&~fixed;if(!reduced)return false;if(reduced!=d[a]){d[a]=reduced;changed=true;}}
   for(const auto&r:relations){Mask reduced=0,choices=d[r.a];while(choices){int x=first(choices);choices&=choices-1;if(r.rows[x]&d[r.b])reduced|=Mask(1)<<x;}
    if(!reduced)return false;if(reduced!=d[r.a]){d[r.a]=reduced;changed=true;}}
  }
  if(depth%3==0&&!injective_possible(d))return false;
  int a=-1;for(int i=0;i<m;i++)if(cardinality(d[i])>1&&(a<0||cardinality(d[i])<cardinality(d[a])||(cardinality(d[i])==cardinality(d[a])&&degree[i]>degree[a])))a=i;
  if(a<0){complete++;for(Mask z:d)answer.push_back(first(z));return true;}
  Mask choices=d[a];while(choices&&!capped){int x=first(choices);choices&=choices-1;auto next=d;next[a]=Mask(1)<<x;if(enumerate(next,depth+1))return true;}return false;
 };
 if(argc>2){int fixedCount;std::cin>>fixedCount;while(fixedCount--){int g,x;std::cin>>g>>x;if(index.count(g))domain[index[g]]&=Mask(1)<<x;}}
 bool sat=enumerate(domain,0);std::cout<<"{\"status\":\""<<(sat?"SAT":capped?"CAPPED":"UNSAT")<<"\",\"nodes\":"<<nodes<<",\"complete_assignments\":"<<complete<<",\"assignment\":[";
 for(int i=0;i<(int)answer.size();i++){if(i)std::cout<<',';std::cout<<'['<<glyph[i]<<','<<answer[i]<<']';}std::cout<<"]}\n";
}
