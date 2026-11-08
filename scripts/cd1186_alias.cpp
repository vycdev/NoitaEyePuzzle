// Exact finite alias quotient for M1: a fixed previous letter exposes a
// cyclically shifted AF schedule. Hashes index; complete vectors decide.
#define CD1186_LIBRARY
#include "cd1186_solver.cpp"
struct Item{uint64_t h;uint32_t code;};
struct Par{int P,k,u,e,c,v;};
vector<int> periods={13,17,19,23},exponents;
Par unpack(uint32_t x){Par a;a.v=x%6;x/=6;a.c=x%83;x/=83;a.e=exponents[x%40];x/=40;a.u=1+x%82;x/=82;a.k=x%6;x/=6;a.P=periods[x];return a;}
vector<unsigned char> sig(Engine& en,Par a,int cells){
 array<int,83> names;names.fill(-1);int next=0;vector<unsigned char> s;s.reserve(cells*27);
 for(int t=0;t<cells;t++){int h=(t+a.v)%a.P+a.P*a.k;for(int z=0;z<27;z++){int x=en.ranks[h][(a.u*en.powers[a.e][z]+a.c)%83];if(names[x]<0)names[x]=next++;s.push_back(names[x]);}}return s;
}
int main(int argc,char** argv){
 for(int e=1;e<82;e++)if(gcd(e,82)==1)exponents.push_back(e);Engine en;en.init();vector<Item> data;data.reserve(39202560);uint32_t code=0;
 for(int P:periods)for(int k=0;k<6;k++)for(int u=1;u<83;u++)for(int e:exponents)for(int c=0;c<83;c++)for(int v=0;v<6;v++){
  auto s=sig(en,{P,k,u,e,c,v},3);uint64_t h=1469598103934665603ULL;for(auto z:s){h^=z;h*=1099511628211ULL;}data.push_back({h,code++});
 }
 sort(data.begin(),data.end(),[](Item a,Item b){return tie(a.h,a.code)<tie(b.h,b.code);});long collisions=0,extra=0,pairs=0;int maxbucket=0;
 for(size_t i=0;i<data.size();){size_t j=i+1;while(j<data.size()&&data[j].h==data[i].h)j++;if(j-i>1){collisions++;maxbucket=max(maxbucket,(int)(j-i));vector<vector<unsigned char>> exact;for(size_t z=i;z<j;z++){auto s=sig(en,unpack(data[z].code),49);for(auto& v:exact){pairs++;if(v==s){extra++;cerr<<"alias "<<data[z].code<<endl;}}exact.push_back(move(s));}}i=j;}
 // Distinct tau phase values for a fixed AF global: exact full-cycle tables
 // differ for some current letter. Naming is already fixed on the read bank.
 long tauchecks=0,taufails=0;
 for(int P:periods)for(int k=0;k<6;k++)for(int u=1;u<83;u++)for(int e:exponents)for(int c=0;c<83;c++)for(int v=0;v<6;v++)for(int w=0;w<v;w++){
  bool diff=false;for(int t=0;t<P&&!diff;t++)for(int a=0;a<27;a++){int site=(u*en.powers[e][a]+c)%83;if(en.ranks[(t+v)%P+P*k][site]!=en.ranks[(t+w)%P+P*k][site]){diff=true;break;}}tauchecks++;taufails+=!diff;
 }
 ofstream out(argv[1]);out<<"{\"status\":\""<<(!extra&&!taufails?"PASS":"FAIL")<<"\",\"shifted_global_tuples\":"<<data.size()<<",\"prefix_hash_collision_groups\":"<<collisions<<",\"largest_bucket\":"<<maxbucket<<",\"exact_vector_pairs\":"<<pairs<<",\"extra_aliases\":"<<extra<<",\"tau_pair_checks\":"<<tauchecks<<",\"tau_alias_failures\":"<<taufails<<"}\n";
}
