// Supplemental post-freeze verification: fixed-key inverse card locations.
// Deliberately never reads the normalized transducer delta table.
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
int main(int argc,char**argv){if(argc!=4)throw std::runtime_error("automaton jobs output");std::ifstream bin(argv[1],std::ios::binary);uint32_t h[4];bin.read((char*)h,16);int N=h[0],A=h[1],K=h[2],M=h[3];std::vector<uint64_t>keys(K);std::vector<uint32_t>col(K),reps(M);bin.read((char*)keys.data(),K*8);bin.read((char*)col.data(),K*4);if(!bin)throw std::runtime_error("read");for(int i=0;i<K;i++)reps[col[i]]=i;
 std::ifstream in(argv[2]);std::ofstream out(argv[3]);int jobs;in>>jobs;for(int job=0;job<jobs;job++){std::string id;int nodes,D,truth;in>>id>>nodes>>D>>truth;std::array<double,3>pi;std::array<std::array<double,3>,3>p;for(double &x:pi)in>>x;for(auto &row:p)for(double &x:row)in>>x;
 std::vector<int>parent(nodes),cipher(nodes),depth(nodes),fork(nodes);std::vector<double>fixed(nodes),threshold(D+1);for(int j=0;j<nodes;j++)in>>parent[j]>>cipher[j]>>depth[j]>>fork[j]>>fixed[j];for(double &x:threshold)in>>x;
 std::vector<uint64_t>accepted(D+1),half(D+1),unrestricted(D+1);std::vector<int>true_ok(D+1,0),letters(nodes);std::vector<std::array<uint8_t,6>>locations(nodes);accepted[0]=M;half[0]=M/2;true_ok[0]=1;unrestricted[0]=M;
 for(int cls=0;cls<M;cls++){auto z=keys[reps[cls]];std::array<int,3>r;std::array<std::array<int,6>,3>inv;for(int &x:r){x=z&7;z>>=3;}for(int a=0;a<A;a++)for(int i=0;i<N;i++){inv[a][z&7]=i;z>>=3;}double cost=0;bool source_ok=true;
  for(int j=0;j<nodes;j++){int par=parent[j],site=par<0?cipher[j]:locations[par][cipher[j]],a=-1;for(int b=0;b<A;b++)if(r[b]==site)a=b;if(a<0)break;letters[j]=a;for(int c=0;c<N;c++)locations[j][c]=inv[a][par<0?c:locations[par][c]];
   if(par<0)cost-=std::log2(pi[a]);else if(fork[j]>1)cost+=fixed[j];else{double pr=p[letters[par]][a];if(pr<=0)source_ok=false;else cost-=std::log2(pr);}
   if(j+1==nodes||depth[j+1]!=depth[j]){int d=depth[j];unrestricted[d]++;if(source_ok&&cost<=threshold[d]+1e-10){accepted[d]++;if(cls<M/2)half[d]++;if(cls==truth)true_ok[d]=1;}}
  }
 }
 out<<"{\"id\":\""<<id<<"\",\"accepted\":[";for(int d=0;d<=D;d++){if(d)out<<',';out<<accepted[d];}out<<"],\"half_accepted\":[";for(int d=0;d<=D;d++){if(d)out<<',';out<<half[d];}out<<"],\"planted_typical\":[";for(int d=0;d<=D;d++){if(d)out<<',';out<<true_ok[d];}out<<"],\"unrestricted\":[";for(int d=0;d<=D;d++){if(d)out<<',';out<<unrestricted[d];}out<<"]}\n";out.flush();std::cerr<<id<<" physical done\n";
 }
}
