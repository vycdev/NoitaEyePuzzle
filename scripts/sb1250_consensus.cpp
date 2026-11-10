// Robust algebraic permutation-power consensus for a synthetic card puzzle.
#include <algorithm>
#include <chrono>
#include <cmath>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
struct Equation {int d,x,y;double w;};
int main(int argc,char**argv){
 if(argc!=4)return 2;std::ifstream in(argv[1]);int n,m;double seconds;unsigned long long seed;in>>n>>m>>seconds>>seed;
 std::vector<Equation> es(m);int depth=0;for(auto&e:es){in>>e.d>>e.x>>e.y>>e.w;depth=std::max(depth,e.d);}
 std::mt19937_64 rng(seed);std::vector<int> B(n),best(n),pw((depth+1)*n);std::iota(B.begin(),B.end(),0);
 auto score=[&](){std::iota(pw.begin(),pw.begin()+n,0);for(int d=1;d<=depth;d++)for(int x=0;x<n;x++)pw[d*n+x]=B[pw[(d-1)*n+x]];double s=0;for(const auto&e:es)if(pw[e.d*n+e.x]==e.y)s+=e.w;return s;};
 auto t0=std::chrono::steady_clock::now();auto elapsed=[&](){return std::chrono::duration<double>(std::chrono::steady_clock::now()-t0).count();};
 double bestscore=-1,total=0;for(auto&e:es)total+=e.w;unsigned long long proposals=0,restarts=0;
 // Fixed seeded annealing; direct one-step equations get a deterministic warm start.
 while(elapsed()<seconds){std::shuffle(B.begin(),B.end(),rng);if(restarts%2==0)for(auto&e:es)if(e.d==1){auto j=std::find(B.begin(),B.end(),e.y)-B.begin();std::swap(B[e.x],B[j]);}
  double current=score();double restart_start=elapsed();double interval=std::min(2.0,std::max(.01,seconds/8));
  while(elapsed()-restart_start<interval&&elapsed()<seconds){int x=rng()%n,y=rng()%n;if(x==y)continue;std::swap(B[x],B[y]);double next=score();double phase=(elapsed()-restart_start)/interval;double temp=std::max(.03,(2.0+total/100)*std::pow(.01,phase));double u=std::generate_canonical<double,53>(rng);if(next>=current||u<std::exp((next-current)/temp))current=next;else std::swap(B[x],B[y]);proposals++;
   if(current>bestscore){bestscore=current;best=B;}
  }restarts++;
 }
 std::ofstream out(argv[2]);out<<"{\"B\":[";for(int i=0;i<n;i++)out<<(i?",":"")<<best[i];out<<"],\"score\":"<<bestscore<<",\"maximum\":"<<total<<",\"proposals\":"<<proposals<<",\"restarts\":"<<restarts<<",\"seconds\":"<<elapsed()<<"}\n";
 return 0;
}
