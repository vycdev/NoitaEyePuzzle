// Supplied synthetic-key physical replay only. No search or key output.
#define main unused_physical_main
#include "rd1039_physical.cpp"
#undef main
int main(){
 ios::sync_with_stdio(false);cin.tie(nullptr);int x,k,u,v;
 while(cin>>N>>A>>B>>x>>k>>u>>v){
  vector<int>q(N);for(int&p:q)cin>>p;ct.assign(B,{});cr.assign(B,{});
  for(int j=0;j<B;j++){int n;cin>>n;ct[j].resize(n);cr[j].resize(n);for(int&p:ct[j])cin>>p;for(int&p:cr[j])cin>>p;}
  if(!cin)return 2;geometry(x,k,u,v);
  bool ok=full(q,q);cout<<"{\"physical_reencrypts\":"<<(ok?"true":"false")<<",\"characters\":";
  int n=0;for(auto&r:ct)n+=r.size();cout<<n<<"}"<<endl;
 }
}
