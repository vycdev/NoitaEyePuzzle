// Prefix relaxation only: reuse the independently controlled A4 transitions, no search.
#define main rt1023_unused_search_main
#include "rt1023_engine.cpp"
#undef main
int main(){
 began=Clock::now();if(!(cin>>N>>A>>M>>cap>>limitKeys>>enumerateUnused>>mode>>maxBands))return 2;
 int count;cin>>count;xs.resize(count);for(int&v:xs)cin>>v;cin>>count;ks.resize(count);for(int&v:ks)cin>>v;
 for(int g=0;g<N;g++)cin>>fixedQ[g];int original[MM];
 for(int j=0;j<M;j++){
  cin>>lens[j]>>original[j];ct[j].resize(lens[j]);cr[j].resize(original[j]);
  for(int&v:ct[j])cin>>v;for(int&v:cr[j])cin>>v;
 }
 for(int a=0;a<A;a++)rd[a]=(N==83&&A==27)?3*a:N*a/A;
 int survivors[25]={};
 for(int x:xs)for(int k:ks){
  xword=x;kword=k;makeActions();started++;
  for(int length=0;length<=24;length++){
   for(int j=0;j<M;j++)plen[j]=min(length,original[j]);
   State s{};if(initialize(s)&&propagate(s))survivors[length]++;
  }
  finished++;
 }
 cout<<"{\"type\":\"summary\",\"status\":\"COMPLETE\",\"keys\":0,\"nodes\":0,\"language_evaluations\":0,\"keywords_started\":"<<started<<",\"keywords_finished\":"<<finished<<",\"seconds\":"<<elapsed()<<",\"legal_keywords_by_uniform_prefix\":[";
 for(int l=0;l<=24;l++){if(l)cout<<',';cout<<survivors[l];}cout<<"]}\n";
}
