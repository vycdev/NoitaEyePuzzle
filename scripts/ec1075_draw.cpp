// Frozen source-conditioned nominal key sampler for these Noita puzzle machines.
#define main census_main1075
#include "ec1075_engine.cpp"
#undef main
#include <random>
int main(int argc,char**argv){init();primePow[0]=1;for(int i=1;i<82;i++)primePow[i]=primePow[i-1]*2%83;string name=argv[1];uint64_t seed=stoull(argv[2]);mt19937_64 rng(seed);uniform_int_distribution<uint64_t>dist(0,82ULL*82*82*83-1);int B;cin>>B;vector<vector<int>>pt(B);vector<array<int,3>>triples;bool seen[27][27][27]={};for(auto&row:pt){int n;cin>>n;row.resize(n);for(int&a:row)cin>>a;for(int j=0;j+1<n;j++){int b=j?row[j-1]:0,a=row[j],c=row[j+1];if(!seen[b][a][c]){seen[b][a][c]=true;triples.push_back({b,a,c});}}}
 for(int attempt=1;attempt<=1000000;attempt++){uint64_t key=dist(rng),z=key;int q=z%83;z/=83;int v=z%82;z/=82;int u=z%82,k=z/82+1;bool ok=true;for(auto tr:triples){auto act=na_update(name,k,u,v,tr[1],tr[0]);if(act[83*tr[2]/27]==83*tr[1]/27){ok=false;break;}}if(!ok)continue;vector<vector<int>>ct;for(auto row:pt){auto d=na_reset(name,q);int b=0;vector<int>out;for(int a:row){out.push_back(d[83*a/27]);auto act=na_update(name,k,u,v,a,b);Perm nd;for(int x=0;x<83;x++)nd[x]=d[act[x]];d=nd;b=a;}ct.push_back(out);}cout<<"{\"key\":"<<key<<",\"draws\":"<<attempt<<",\"ciphertext\":";emitText(ct);cout<<"}\n";return 0;}
 cout<<"{\"key\":null,\"draws\":1000000,\"ciphertext\":[]}\n";
}
