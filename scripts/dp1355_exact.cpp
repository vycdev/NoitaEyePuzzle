// Post-seal oracle diagnostic for synthetic practice messages; no key search.
// Tests one candidate row at a time with all other planted rows/names supplied.
#include <algorithm>
#include <fstream>
#include <iostream>
#include <numeric>
#include <set>
#include <vector>
using namespace std;
int main(int argc,char**argv){
 if(argc!=2)return 1;ifstream f(argv[1]);int n,a,b;f>>n>>a>>b;
 vector<int>r(a),q(n),lengths(b);for(int&x:r)f>>x;for(int&x:q)f>>x;
 vector<vector<int>>T(a,vector<int>(n));for(auto&v:T)for(int&x:v)f>>x;
 vector<vector<int>>pt(b),ct(b);
 for(int k=0;k<b;++k){f>>lengths[k];pt[k].resize(lengths[k]);ct[k].resize(lengths[k]);for(int&x:pt[k])f>>x;for(int&x:ct[k])f>>x;}
 int count;f>>count;vector<vector<vector<int>>>pool(count,vector<vector<int>>(a,vector<int>(n)));
 for(auto&k:pool)for(auto&v:k)for(int&x:v)f>>x;if(!f)return 2;
 auto equivalent=[&](int letter,const vector<int>&row){
  for(int k=0;k<b;++k){vector<int>d=q,next(n);
   for(int z=0;z<lengths[k];++z){int x=pt[k][z];if(d[r[x]]!=ct[k][z])return false;
    const auto&v=(x==letter?row:T[x]);for(int j=0;j<n;++j)next[j]=d[(v[j]+1)%n];d.swap(next);
   }
  }return true;
 };
 if(!equivalent(0,T[0]))return 3;
 cout<<"{\"missing\":[";bool first=true;int basecount=0,onecount=0,twocount=0;
 for(int j=1;j<a;++j){
  set<vector<int>>base,one,two;for(auto&k:pool)base.insert(k[j]);
  bool ok=false;for(auto&v:base)if(equivalent(j,v)){ok=true;break;}
  if(ok){++basecount;++onecount;++twocount;continue;}
  auto extend=[&](const set<vector<int>>&src,set<vector<int>>&dst){
   for(auto row:src)for(int x=0;x<n;++x)for(int y=x+1;y<n;++y){
    auto v=row;swap(v[x],v[y]);for(int&z:v){if(z==x)z=y;else if(z==y)z=x;}
    bool good=true;for(int z:r)if((v[z]+1)%n==r[j])good=false;if(good)dst.insert(v);
   }
  };
  extend(base,one);int depth=-1;
  for(auto&v:one)if(equivalent(j,v)){depth=1;break;}
  if(depth==1){++onecount;++twocount;}
  else{extend(one,two);for(auto&v:two)if(equivalent(j,v)){depth=2;++twocount;break;}}
  int exact=-1;if(one.count(T[j]))exact=1;else{if(two.empty())extend(one,two);if(two.count(T[j]))exact=2;}
  if(!first)cout<<',';first=false;
  cout<<"{\"letter\":"<<j<<",\"minimum_legal_depth\":"<<depth<<",\"exact_planted_minimum_legal_depth\":"<<exact<<",\"one_bank_size\":"<<one.size()<<",\"two_bank_size\":"<<two.size()<<'}';
 }
 cout<<"],\"base_coverage\":"<<basecount<<",\"one_coverage\":"<<onecount<<",\"two_coverage\":"<<twocount<<"}\n";
}
