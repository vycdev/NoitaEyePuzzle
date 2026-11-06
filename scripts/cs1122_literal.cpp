// Independent literal puzzle-card replay. No search/circuit code is included.
#include <algorithm>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
int main(int argc,char**argv){try{if(argc!=2)throw runtime_error("usage replay-input");ifstream in(argv[1]);int count;in>>count;long long chars=0;for(int k=0;k<count;k++){
 int n,A,m,s,E,B;in>>n>>A>>m>>s>>E>>B;vector<pair<int,int>>edges(E);for(auto&[x,y]:edges)in>>x>>y;
 vector<int>N(n),h(A),D0(n,-1);for(int&x:N)in>>x;for(int&x:h)in>>x;
 for(int g=0;g<n;g++){if(N[g]<0||N[g]>=n||D0[N[g]]>=0)throw runtime_error("naming not injective");D0[N[g]]=g;}
 for(int c:h)if(c<0||c>E)throw runtime_error("map out of bounds");
 vector<int>bank(n,-1);for(int a=0;a<A;a++){int x=(m*a+s)%n;if(bank[x]>=0)throw runtime_error("bank not injective");bank[x]=a;}
 for(int b=0;b<B;b++){int L;in>>L;vector<int>ct(L),pt;for(int&g:ct)in>>g;int P;in>>P;if(P!=L)throw runtime_error("reported plaintext length");vector<int>expected(L);for(int&a:expected)in>>a;auto D=D0;
  for(int g:ct){int pos=find(D.begin(),D.end(),g)-D.begin();if(pos==n||bank[pos]<0)throw runtime_error("not a complete legal key");int a=bank[pos];pt.push_back(a);if(h[a]){auto[x,y]=edges[h[a]-1];swap(D[x],D[y]);}rotate(D.begin(),D.begin()+1,D.end());chars++;}
  if(pt!=expected)throw runtime_error("reported plaintext differs from independent card decode");
  // Literal forward reencryption of the independently decoded full source.
  D=D0;for(int t=0;t<L;t++){int a=pt[t];if(D[(m*a+s)%n]!=ct[t])throw runtime_error("reencryption differs");if(h[a]){auto[x,y]=edges[h[a]-1];swap(D[x],D[y]);}rotate(D.begin(),D.begin()+1,D.end());}
 }
 }if(!in)throw runtime_error("truncated replay input");cout<<"{\"status\":\"PASS\",\"keys\":"<<count<<",\"characters\":"<<chars<<"}\n";
 }catch(const exception&e){cerr<<e.what()<<'\n';return 2;}return 0;}
