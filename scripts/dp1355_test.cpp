// Deterministic checks of diversity constraints on an artificial practice deck.
#define main dp1355_search_main
#include "dp1355_search.cpp"
#undef main
#include <cassert>
int main(int argc,char**argv){
 assert(argc==2);n=29;a=27;m=1;rs.resize(a);lookup.assign(n,-1);
 for(int j=0;j<a;++j){rs[j]=29*j/27;lookup[rs[j]]=j;}
 rng.seed(135599991);vector<Key> keys;for(int k=0;k<6;++k)keys.push_back(randomkey());
 ofstream f(argv[1]);f<<6<<' ';for(auto&k:keys)for(auto&row:k.t)for(int v:row)f<<v<<' ';f.close();
 setenv("DP1355_VARIANT","TABOO",1);diversity_setup(argv[1]);assert(chosen.size()==13);
 Key k=keys[0];for(int j=1;j<a;++j)k.t[j]=consensus[j];assert(penalty(k)==520.);
 int j=chosen[0];do{k.t[j]=randomrow(j);}while(k.t[j]==consensus[j]);assert(penalty(k)==480.);
 chosen.clear();setenv("DP1355_VARIANT","FORCE",1);poolvalues.clear();consensus.clear();diversity_setup(argv[1]);assert(chosen.size()==7);
 k=keys[0];assert(!allowed(k));force_rows(k);assert(allowed(k));
 int accepted=0,rejected=0;
 for(int i=0;i<2000;++i){Key proposed=mutate(k);if(allowed(proposed)){k=proposed;++accepted;}else ++rejected;
  for(int z=1;z<a;++z)assert(rowlegal(k.t[z],z));assert(allowed(k));}
 force_active=false;assert(allowed(keys[0]));
 cout<<"{\"status\":\"PASS\",\"taboo_penalty_checks\":2,\"force_mutations\":2000,\"accepted\":"<<accepted<<",\"excluded\":"<<rejected<<",\"release_allows_pool\":true}\n";
}
