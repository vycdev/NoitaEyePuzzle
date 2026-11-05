// Exact source-conditioned no-double census for the frozen Noita puzzle plant.
#define main census_main1075
#include "ec1075_engine.cpp"
#undef main
#include <set>
int main(int argc,char**argv){init();primePow[0]=1;for(int i=1;i<82;i++)primePow[i]=primePow[i-1]*2%83;string name=argv[1];int B;cin>>B;set<array<int,3>>unique;for(int bi=0;bi<B;bi++){int n;cin>>n;vector<int>row(n);for(int&a:row)cin>>a;for(int j=0;j+1<n;j++)unique.insert({j?row[j-1]:0,row[j],row[j+1]});}uint64_t cores=0;vector<uint64_t>bases;for(int k=1;k<=82;k++)for(int u=0;u<82;u++)for(int v=0;v<82;v++){bool ok=true;for(auto t:unique){auto p=na_update(name,k,u,v,t[1],t[0]);if(p[83*t[2]/27]==83*t[1]/27){ok=false;break;}}if(ok){cores++;bases.push_back((((k-1)*82ULL+u)*82+v)*83);}}cout<<"{\"core_tuples_tested\":551368,\"actual_distinct_triples\":"<<unique.size()<<",\"double_free_cores\":"<<cores<<",\"double_free_nominal_keys\":"<<cores*83<<",\"core_key_bases\":[";for(int i=0;i<(int)bases.size();i++){if(i)cout<<',';cout<<bases[i];}cout<<"]}\n";}
