// Independent literal forward recount. No inverse search, cached prefix state,
// graph support table, branch ordering, score or selector is called.
#include "m85_1079_fold_recipe.hpp"
int graphHeight(const string&m,int s,int A){int z=m=="CYL7"?s/7:3*(s%9)+(s/9)%3;return 1+z%A;}
int main(){init();int C;cin>>C;uint64_t chars=0,wits=0;for(int c=0;c<C;c++){string name;int N,A,W,B;cin>>name>>N>>A>>W>>B;vector<vector<int>>ct(B);for(auto&r:ct){int n;cin>>n;r.resize(n);for(int&y:r)cin>>y;}Model model0;if(name=="FOLDMOB")model0=model(name);
 for(int w=0;w<W;w++){uint64_t key;cin>>key;vector<int>sigma(N);for(int&y:sigma)cin>>y;Perm initial=ident();if(name=="FOLDMOB")initial=reset(model0,key);for(int b=0;b<B;b++){int s=key;Perm deck=initial;int n;cin>>n;if(n!=(int)ct[b].size())return 2;for(int t=0;t<n;t++){int a,y;cin>>a;if(a<0||a>=A)return 3;
  if(name=="FOLDMOB"){y=sigma[deck[model0.bank[a]]];auto action=model0.gen[a%3];Perm next;for(int x=0;x<83;x++)next[x]=deck[action[x]];deck=next;}
  else{int h=graphHeight(name,s,A),unit=0,seen=0;vector<int>units;for(int x=1;x<N;x++)if(gcd(x,N)==1)units.push_back(x);unit=units[(h-1)%units.size()];int iv=1;while(iv*unit%N!=1)iv++;s=(s+(a+1)*iv)%N;y=sigma[s];}
  if(y!=ct[b][t]){cerr<<"literal mismatch call "<<c<<" witness "<<w<<" body "<<b<<" offset "<<t<<'\n';return 4;}chars++;
 }}wits++;}}
 cout<<"{\"calls\":"<<C<<",\"witnesses\":"<<wits<<",\"characters\":"<<chars<<",\"mismatches\":0}\n";
}
