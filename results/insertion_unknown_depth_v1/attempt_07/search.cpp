#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>
int main(int argc,char**argv){
 if(argc!=5)return 2; std::ifstream in(argv[1]); int n,m,E; unsigned long long seed=std::stoull(argv[2]);
 if(!(in>>n>>m>>E)||n!=83||m<1||m>32||E<1)return 3;
 std::vector<std::array<int,82>> rows(E); for(auto&r:rows)for(int&v:r)if(!(in>>v))return 4;
 std::mt19937_64 g(seed); std::uniform_real_distribution<double> u(0,1); std::uniform_int_distribution<int> ix(0,81);
 auto score=[&](const std::array<int,83>&cnt,int occ){auto c=cnt; std::sort(c.begin(),c.end(),std::greater<int>()); int covered=0;for(int i=0;i<m;i++)covered+=c[i];return (E-covered)+0.01*occ;};
 std::array<int,82> best{}; double global=1e99; int bestocc=0,bestk=0; std::vector<int> rr(E),nr(E); constexpr int R=8,S=100000;
 std::ofstream out(argv[3]);if(!out)return 5;out<<"{\"restarts\":"<<R<<",\"steps_per_restart\":"<<S<<",\"restart_minima\":[";
 for(int rep=0;rep<R;rep++){
  std::array<int,82>b{};for(int&v:b)v=(g()&1);std::array<int,83>cnt{};
  auto rebuild=[&](){cnt.fill(0);for(int i=0;i<E;i++){int d=0;for(int j=0;j<82;j++)d+=rows[i][j]*(2*b[j]-1);if((d&1)||d< -82||d>82)return false;rr[i]=(82+d)/2;cnt[rr[i]]++;}return true;};
  if(!rebuild())return 6;int occ=std::count_if(cnt.begin(),cnt.end(),[](int x){return x>0;});double cur=score(cnt,occ);int local=occ;
  auto keep=[&](){if(cur<global){global=cur;best=b;bestocc=occ;bestk=std::accumulate(b.begin(),b.end(),0);}};keep();
  for(int step=0;step<S;step++){
   int a=ix(g),z=ix(g);bool swap=(u(g)<0.5); if(swap){int one=-1,zero=-1;for(int t=0;t<82;t++){int q=ix(g);if(b[q]&&! (one>=0))one=q;if(!b[q]&&zero<0)zero=q;if(one>=0&&zero>=0)break;}if(one<0||zero<0)swap=false;else{a=one;z=zero;}}
   if(!swap){a=ix(g);z=-1;}
   auto nb=b;if(swap){nb[a]=0;nb[z]=1;}else nb[a]^=1;
   std::array<int,83>nc=cnt;int no=occ;bool valid=true;
   for(int i=0;i<E;i++){int delta=0;if(swap)delta=-rows[i][a]+rows[i][z];else delta=(nb[a]?1:-1)*rows[i][a];nr[i]=rr[i]+delta;if(nr[i]<0||nr[i]>82){valid=false;break;}if(--nc[rr[i]]==0)--no;if(nc[nr[i]]++==0)++no;}
   if(!valid)continue;double ns=score(nc,no),temp=6.0*std::pow(1.0/120.0,double(step)/(S-1));
   if(ns<=cur||u(g)<std::exp((cur-ns)/temp)){b=nb;rr.swap(nr);cnt=nc;occ=no;cur=ns;local=std::min(local,occ);keep();}
  }
  if(rep)out<<',';out<<local;
 }
 out<<"],\"best_support\":"<<bestocc<<",\"side_count\":"<<bestk<<",\"side_bits\":[";for(int i=0;i<82;i++){if(i)out<<',';out<<best[i];}out<<"]}\n";return 0;
}


