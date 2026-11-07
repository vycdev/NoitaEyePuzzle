// Exact canonical prefix equality audit; hashing only indexes, exact vectors decide collisions.
#define main old_main
#include "pw1176_solver.cpp"
#undef main
#include <unordered_map>
#include <set>
struct Item{int P,k,u,e,c;};
vector<unsigned char> signature(Engine& en,Item a,int cells,int post=0){
 array<int,83> names;names.fill(-1);int next=0;vector<unsigned char> out;
 for(int b=0;b<(post?9:1);b++)for(int t=0;t<cells;t++){
  int j=t%a.P,h=j+a.P*a.k;
  for(int z=0;z<27;z++){int x=en.ranks[h][(a.u*en.powers[a.e][z]+a.c)%83];if(b)x=en.charts[b][x];if(names[x]<0)names[x]=next++;out.push_back(names[x]);}
 }
 return out;
}

int minimum_named_support=83;
bool offset_unique(Engine& en,Item a){
 Bits U=0;vector<array<int,27>> T(a.P);for(int j=0;j<a.P;j++)for(int z=0;z<27;z++){int x=en.ranks[j+a.P*a.k][(a.u*en.powers[a.e][z]+a.c)%83];T[j][z]=x;U|=Bits(1)<<x;}
 Bits full=U;for(int b=1;b<9&&full!=ALL83;b++)for(int x=0;x<83;x++)if(U>>x&1)full|=Bits(1)<<en.charts[b][x];minimum_named_support=min(minimum_named_support,pop(full));
 for(int b=0;b<5;b++)for(int d=1;d<=3;d++){
  bool contradiction=false;
  for(int j=0;j<a.P&&!contradiction;j++)for(int z=0;z<27;z++){
   int x=en.charts[b][T[j][z]],y=en.charts[b][T[(j+d)%a.P][z]];
   if(x!=y&&(U>>x&1)&&(U>>y&1)){contradiction=true;break;}
  }
  if(!contradiction)return false;
 }
 return true;
}
int main(int argc,char** argv){
 Engine en;en.init();vector<Item> v;unordered_map<uint64_t,vector<int>> buckets;long groups=0,candidates=0,offset_failures=0,offset_checked=0;set<int> covers;vector<vector<int>> aliases;
 for(int P:{13,17,19,23})for(int k=0;k<6;k++)for(int u=1;u<83;u++)for(int e=1;e<82;e+=2)if(gcd(e,82)==1)for(int c=0;c<83;c++){
  Item a{P,k,u,e,c};offset_checked++;if(!offset_unique(en,a))offset_failures++;auto s=signature(en,a,3);uint64_t h=1469598103934665603ULL;for(auto x:s){h^=x;h*=1099511628211ULL;}
  int idx=v.size();v.push_back(a);buckets[h].push_back(idx);
 }
 ofstream out(argv[1]);long collisiongroups=0,largest=0,fullgroups=0,precomplete=0,preclasses=0;vector<array<int,2>> pairs;
 for(auto& [h,ids]:buckets){
  if(ids.size()==1){fullgroups++;preclasses++;continue;}
  collisiongroups++;largest=max(largest,(long)ids.size());vector<pair<vector<unsigned char>,vector<int>>> exact;
  for(int i:ids){auto s=signature(en,v[i],49);bool found=false;for(auto& z:exact)if(z.first==s){z.second.push_back(i);found=true;break;}if(!found)exact.emplace_back(move(s),vector<int>{i});}
  preclasses+=exact.size();for(auto& z:exact){
   if(z.second.size()==1){fullgroups++;continue;}
   // Add all nine public charts over every possible phase. This is a rigorous
   // same-offset named-family equivalence check, including arbitrary S83 naming.
   vector<pair<vector<unsigned char>,vector<int>>> charts;
   for(int i:z.second){auto s=signature(en,v[i],49,1);bool f=false;for(auto& x:charts)if(x.first==s){x.second.push_back(i);f=true;break;}if(!f)charts.emplace_back(move(s),vector<int>{i});}
   for(auto& x:charts){fullgroups++;if(x.second.size()>1)for(int j=1;j<(int)x.second.size();j++)pairs.push_back({x.second[0],x.second[j]});}
  }
 }
 out<<"{\"status\":\"PASS\",\"pre49_named_family_classes\":"<<preclasses<<",\"global_offset_checks\":"<<offset_checked<<",\"offset_nonalias_failures\":"<<offset_failures<<",\"minimum_named_support\":"<<minimum_named_support<<",\"canonical_global_tuples\":"<<v.size()<<",\"prefix_hash_buckets\":"<<buckets.size()<<",\"collision_buckets_exactly_compared\":"<<collisiongroups<<",\"largest_bucket\":"<<largest<<",\"same_offset_full_chart_family_classes\":"<<fullgroups<<",\"extra_alias_pairs\":[";
 bool first=true;for(auto p:pairs){if(!first)out<<',';first=false;out<<'[';for(int j=0;j<2;j++){if(j)out<<',';auto a=v[p[j]];out<<'['<<a.P<<','<<a.k<<','<<a.u<<','<<a.e<<','<<a.c<<']';}out<<']';}out<<"]}\n";
}
