// Independent literal forward replay of sealed puzzle witnesses. No inverse
// decoding, sparse reset search, selector or pruning functions are called.
#include "fm1077_recipe.hpp"
int main(){init();primePow[0]=1;for(int i=1;i<82;i++)primePow[i]=primePow[i-1]*2%83;int C;cin>>C;uint64_t pairs=0,chars=0;for(int c=0;c<C;c++){string name;int W,B;cin>>name>>W>>B;bool NA=name=="AQ82"||name=="AT82"||name=="ABIT82"||name=="AQ41"||name=="DTRI"||name=="S3C7C41";Model m;if(!NA)m=model(name);vector<int>bank=NA?vector<int>(27):m.bank;if(NA)for(int a=0;a<27;a++)bank[a]=83*a/27;vector<vector<int>>ct(B);for(auto&r:ct){int n;cin>>n;r.resize(n);for(int&x:r)cin>>x;}
 for(int w=0;w<W;w++){uint64_t key;cin>>key;Perm naming;for(int&x:naming)cin>>x;int q=key%83,v=key/83%82,u=key/(83*82)%82,k=key/(83*82*82)+1;Perm ini=NA?na_reset(name,q):reset(m,key);for(int b=0;b<B;b++){auto d=ini;int n;cin>>n;if(n!=(int)ct[b].size())return 2;int prev=0;for(int t=0;t<n;t++){int a;cin>>a;if(a<0||a>=27||naming[d[bank[a]]]!=ct[b][t]){cerr<<"Forward replay mismatch call"<<c<<" witness"<<w<<" body"<<b<<" offset"<<t<<'\n';return 3;}auto act=NA?na_update(name,k,u,v,a,prev):m.gen[a%m.gen.size()];Perm next;for(int x=0;x<83;x++)next[x]=d[act[x]];d=next;prev=a;chars++;}}pairs++;}}
 cout<<"{\"calls\":"<<C<<",\"witnesses\":"<<pairs<<",\"characters\":"<<chars<<",\"mismatches\":0}\n";
}
