// Exact enumeration over distinct encryption-map classes from counter482.
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
int main(int argc,char**argv){if(argc!=4)throw std::runtime_error("automaton jobs output");std::ifstream bin(argv[1],std::ios::binary);uint32_t h[4];bin.read((char*)h,16);int N=h[0],A=h[1],K=h[2],M=h[3];std::vector<uint64_t>keys(K);std::vector<uint32_t>col(K),delta(K*A),reps(M);bin.read((char*)keys.data(),K*8);bin.read((char*)col.data(),K*4);bin.read((char*)delta.data(),K*A*4);if(!bin)throw std::runtime_error("read");for(int i=0;i<K;i++)reps[col[i]]=i;
 std::ifstream in(argv[2]);std::ofstream out(argv[3]);int jobs;in>>jobs;for(int job=0;job<jobs;job++){std::string id;int nodes,depthmax,truth;in>>id>>nodes>>depthmax>>truth;std::array<double,3>pi;std::array<std::array<double,3>,3>p;for(double &x:pi)in>>x;for(auto &row:p)for(double &x:row)in>>x;
 std::vector<int>parent(nodes),cipher(nodes),depth(nodes),fork(nodes);std::vector<double>fixed(nodes),threshold(depthmax+1);for(int j=0;j<nodes;j++)in>>parent[j]>>cipher[j]>>depth[j]>>fork[j]>>fixed[j];for(double &x:threshold)in>>x;if(!in)throw std::runtime_error("job parse");
 std::vector<uint64_t>accepted(depthmax+1),half(depthmax+1);std::vector<int>true_ok(depthmax+1,0),states(nodes),letters(nodes);accepted[0]=M;half[0]=M/2;true_ok[0]=1;
 for(int cls=0;cls<M;cls++){double cost=0;bool ok=true;for(int j=0;j<nodes;j++){int s=parent[j]<0?reps[cls]:states[parent[j]],a=-1;uint64_t z=keys[s];for(int b=0;b<A;b++){if(int(z&7)==cipher[j])a=b;z>>=3;}if(a<0){ok=false;break;}states[j]=delta[s*A+a];letters[j]=a;
   if(parent[j]<0)cost-=std::log2(pi[a]);else if(fork[j]>1)cost+=fixed[j];else{double pr=p[letters[parent[j]]][a];if(pr<=0){ok=false;break;}cost-=std::log2(pr);}
   if(j+1==nodes||depth[j+1]!=depth[j]){int d=depth[j];if(cost<=threshold[d]+1e-10){accepted[d]++;if(cls<M/2)half[d]++;if(cls==truth)true_ok[d]=1;}}
  }(void)ok;}
 out<<"{\"id\":\""<<id<<"\",\"accepted\":[";for(int d=0;d<=depthmax;d++){if(d)out<<',';out<<accepted[d];}out<<"],\"half_accepted\":[";for(int d=0;d<=depthmax;d++){if(d)out<<',';out<<half[d];}out<<"],\"planted_typical\":[";for(int d=0;d<=depthmax;d++){if(d)out<<',';out<<true_ok[d];}out<<"]}\n";out.flush();std::cerr<<id<<" done\n";
 }
}
