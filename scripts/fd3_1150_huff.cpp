// One-thread complete finite additive/differential puzzle-key census.
#include <vector>
#include <iostream>
using namespace std;
int main(){int nb,p,ns,mode;cin>>nb>>p>>ns>>mode;vector<vector<int>> c(nb);for(auto&r:c){int n;cin>>n;r.resize(n);for(int&v:r)cin>>v;}vector<int> accept(ns);for(int&v:accept)cin>>v;vector<vector<int>> T(ns,vector<int>(83));for(auto&r:T)for(int&v:r)cin>>v;vector<int> key(p);long long total=1,tested=0;for(int i=0;i<p;i++)total*=83;
 for(long long code=0;code<total;code++){long long z=code;for(int i=p-1;i>=0;i--){key[i]=z%83;z/=83;}tested++;bool ok=true;
 for(auto&r:c){int st=0,prev=0;for(int i=0;i<(int)r.size();i++){int raw=mode?(prev+r[i]-key[0]+83)%83:(r[i]-key[i%p]+83)%83;prev=raw;st=T[st][raw];}if(!accept[st]){ok=false;break;}}
 if(ok){cout<<"SAT "<<tested;for(int k:key)cout<<" "<<k;cout<<"\n";return 0;}}
 cout<<"UNSAT "<<tested<<"\n";
}
