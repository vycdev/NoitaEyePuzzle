// Independent exhaustive oracle: complete keys and physical decks only.
#include <algorithm>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
struct Body{vector<int>p,c;};
int distanceOf(const vector<int>&p){int n=p.size(),cycles=0;vector<bool>seen(n);
 for(int i=0;i<n;i++)if(!seen[i]){++cycles;int j=i;while(!seen[j]){seen[j]=true;j=p[j];}}return n-cycles;}
bool fit(const vector<int>&r,const vector<vector<int>>&u,const vector<Body>&bs){int n=u[0].size();
 for(auto&b:bs){vector<int>deck(n);iota(deck.begin(),deck.end(),0);
  for(int t=0;t<(int)b.p.size();t++){int a=b.p[t];if(deck[r[a]]!=b.c[t])return false;
   // Scatter labeled cards to their new sites, independently of pull propagation.
   vector<int>inv(n),next(n);for(int j=0;j<n;j++)inv[u[a][j]]=j;
   for(int old=0;old<n;old++)next[inv[old]]=deck[old];deck=next;
  }}return true;}
int main(int argc,char**argv){if(argc!=4)return 2;ifstream f(argv[1]);ofstream out(argv[2]),receipt(argv[3]);
 int n,A,m,cy,en,rb,B;double cap;f>>n>>A>>m>>cy>>cap>>en>>rb>>B;
 vector<Body>bs;for(int j=0;j<B;j++){int l;f>>l;Body b;b.p.resize(l);b.c.resize(l);for(int&x:b.p)f>>x;for(int&x:b.c)f>>x;bs.push_back(b);}
 vector<int>id(n);iota(id.begin(),id.end(),0);vector<vector<int>>ts;auto p=id;
 do{int d=distanceOf(p);if(d<=m&&(m-d)%2==0)ts.push_back(p);}while(next_permutation(p.begin(),p.end()));
 uint64_t prior=0,consistent=0,siteShuffles=0;vector<int>s=id,r(A);vector<vector<int>>u(A);
 auto signature=[&](){for(int x:r)out<<x<<",";out<<"|";for(int x:s)out<<x<<",";out<<"|";for(auto&row:u){for(int x:row)out<<x<<",";out<<";";}out<<"\n";};
 auto actions=[&](auto&&self,int a)->void{
  if(a==A){++prior;if(fit(r,u,bs)){++consistent;signature();}return;}
  for(auto&t:ts){vector<int>row(n);for(int j=0;j<n;j++)row[j]=s[t[j]];bool ok=true;
   for(int b:r)if(row[b]==r[a])ok=false;if(ok){u[a]=row;self(self,a+1);}}
 };
 auto readers=[&](auto&&self,int a)->void{
  if(a==A){if(cy)for(int x:r)for(int y:r)if(s[x]==y)return;actions(actions,0);return;}
  for(int x=0;x<n;x++){bool used=false;for(int j=0;j<a;j++)if(r[j]==x)used=true;if(!used){r[a]=x;self(self,a+1);}}
 };
 if(cy){vector<int>order;for(int i=1;i<n;i++)order.push_back(i);
  do{s[0]=order[0];for(int j=0;j<n-2;j++)s[order[j]]=order[j+1];s[order.back()]=0;++siteShuffles;readers(readers,0);}while(next_permutation(order.begin(),order.end()));
 }else do{s=p; ++siteShuffles;readers(readers,0);}while(next_permutation(p.begin(),p.end()));
 receipt<<"{\"N\":"<<n<<",\"A\":"<<A<<",\"m\":"<<m<<",\"S_count\":"<<siteShuffles<<",\"T_support\":"<<ts.size()<<",\"legal_gauge_keys\":"<<prior<<",\"consistent_keys\":"<<consistent<<"}\n";
}
