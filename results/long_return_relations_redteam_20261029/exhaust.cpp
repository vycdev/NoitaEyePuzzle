#include <algorithm>
#include <cstdio>
#include <numeric>
#include <vector>
using P=std::vector<int>;
P mul(const P&a,const P&b){P c(a.size());for(int i=0;i<(int)a.size();i++)c[i]=a[b[i]];return c;}
P inverse(const P&a){P b(a.size());for(int i=0;i<(int)a.size();i++)b[a[i]]=i;return b;}
int main(){for(int n=2;n<=6;n++){P p(n);std::iota(p.begin(),p.end(),0);std::vector<P> ps;do{ps.push_back(p);}while(std::next_permutation(p.begin(),p.end())); std::vector<P> ds;if(n<=4)ds=ps;else {ds.push_back(ps[0]);for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){P d=ps[0];std::swap(d[i],d[j]);ds.push_back(d);}} unsigned long long tests=0;for(auto&u:ps){auto iu=inverse(u);for(auto&v:ps)for(auto&d:ds){auto dn=mul(mul(iu,d),v);P dl=ps[0],dr=d; if(mul(inverse(mul(dl,u)),mul(dr,v))!=dn)return 3; for(int a=0;a<n;a++)for(int b=0;b<n;b++){if((dl[a]==dr[b])!=(d[b]==a))return 1; if(u[dn[b]]!=d[v[b]])return 2; tests++;}}}printf("N=%d U=%zu V=%zu Delta=%zu reader_pairs=%d cases=%llu PASS\n",n,ps.size(),ps.size(),ds.size(),n*n,tests);} }
