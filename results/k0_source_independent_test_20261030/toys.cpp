// Step379: exhaustive support census, no input data. One serial worker.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <functional>
#include <fstream>
#include <iostream>
#include <numeric>
#include <set>
#include <stdexcept>
#include <vector>
using P=std::array<int,6>;
int N,A=2,L=10; P ID;
int parity(const P&p){int z=0;for(int i=0;i<N;i++)for(int j=i+1;j<N;j++)z^=(p[i]>p[j]);return z;}
P conjugate(const P&p,const P&g){P q=ID;for(int i=0;i<N;i++)q[g[i]]=g[p[i]];return q;}
uint64_t code(const P&p){uint64_t v=0;for(int i=0;i<N;i++)v=v*N+p[i];return v;}
struct Census{
 bool lf;std::vector<std::vector<unsigned char>>hit;std::vector<std::vector<uint64_t>>targets;
 uint64_t nodes=0,keys=0;std::array<P,2>U;bool core,shared;std::ofstream cert;
 Census(bool b,const char*path):lf(b),cert(path){
  if(!cert)throw std::runtime_error("certificate output");
  hit.resize(L+1);targets.resize(L+1);size_t n=1;
  for(int t=0;t<=L;t++){hit[t].resize(n);n*=N;}
  std::function<void(int,int,int,uint64_t)>gen=[&](int t,int mx,int last,uint64_t c){
   targets[t].push_back(c);if(t==L)return;
   for(int a=0;a<=std::min(N-1,mx+1);a++)if(a!=last)gen(t+1,std::max(mx,a),a,c*N+a);
  };gen(0,-1,-1,0);
 }
 void walk(int t,const P&D,int last,int history,int hl,P binding,int used,uint64_t canonical,int word){
  if(t==L&&shared&&!(hit[t][canonical]&4)){
   cert<<canonical<<' '<<word;for(const auto&p:U)for(int i=0;i<N;i++)cert<<' '<<p[i];cert<<'\n';
  }
  ++nodes;hit[t][canonical]|=1|(core?2:0)|(shared?4:0);if(t==L)return;
  P E=D;
  if(lf&&last>=0){int at=std::find(D.begin(),D.begin()+N,last)-D.begin();if(at<A)std::swap(E[at],E[A]);}
  int sum=0;for(int j=0;j<hl;j++)sum+=(history>>j)&1;
  for(int a=0;a<2;a++){
   int h=lf?(sum-a+2*A)%A:a,c=E[h];if(c==last)throw std::runtime_error("adjacent double");
   auto b=binding;int u=used;if(b[c]<0)b[c]=u++;
   P next=ID;for(int s=0;s<N;s++)next[s]=D[U[a][s]];
   walk(t+1,next,c,((history<<1)|a)&7,std::min(3,hl+1),b,u,canonical*N+b[c],(word<<1)|a);
  }
 }
 void run(const std::vector<P>&perms){
  std::array<std::vector<P>,2>legal;
  for(const auto&p:perms)for(int a=0;a<2;a++){bool ok=true;for(int r=0;r<A;r++)ok&=p[r]!=a;if(ok)legal[a].push_back(p);}
  // Conjugation fixes readers AND the LF4 distinguished first spare.
  std::vector<P>gauge;for(const auto&g:perms){bool ok=true;for(int r=0;r<=A;r++)ok&=g[r]==r;if(ok)gauge.push_back(g);}
  std::vector<P>reps;
  for(const auto&p:legal[0]){auto c=code(p);bool rep=true;for(const auto&g:gauge)if(code(conjugate(p,g))<c){rep=false;break;}if(rep)reps.push_back(p);}
  for(const auto&p:reps)for(const auto&q:legal[1]){
   U={p,q};core=parity(p)==(N-1)%2&&parity(q)==(N-1)%2;shared=parity(p)==parity(q);keys++;
   P binding;binding.fill(-1);walk(0,ID,-1,0,0,binding,0,0,0);
  }
  std::cout<<"{\"N\":"<<N<<",\"A\":"<<A<<",\"inputs_used\":2,\"family\":\""<<(lf?"LF4":"K0")<<"\",\"normalized_action_tuples\":"<<keys<<",\"tree_nodes\":"<<nodes<<",\"lengths\":[";
  for(int t=0;t<=L;t++){
   if(t)std::cout<<',';uint64_t any=0,co=0,sh=0,miss=0;std::vector<int>witness;
   for(auto c:targets[t]){any+=!!(hit[t][c]&1);co+=!!(hit[t][c]&2);sh+=!!(hit[t][c]&4);if(!(hit[t][c]&4)&&witness.empty()&&t){auto v=c;witness.resize(t);for(int j=t-1;j>=0;j--){witness[j]=v%N;v/=N;}}miss+=!(hit[t][c]&1);}
   std::cout<<"{\"length\":"<<t<<",\"kernel_classes\":"<<targets[t].size()<<",\"relaxed_covered\":"<<any<<",\"cycle_even_tape_covered\":"<<co<<",\"shared_parity_covered\":"<<sh<<",\"shared_parity_missing_witness\":[";
   for(size_t j=0;j<witness.size();j++){if(j)std::cout<<',';std::cout<<witness[j];}std::cout<<"]}";
  }std::cout<<"]}"<<std::endl;
 }
};
int main(int argc,char**argv){
 if(argc!=5)throw std::runtime_error("N family A certificates");N=std::stoi(argv[1]);A=std::stoi(argv[3]);if(N<5||N>6||A<2||A>3)throw std::runtime_error("N/A");
 std::iota(ID.begin(),ID.end(),0);std::vector<P>perms;P p=ID;
 do{perms.push_back(p);}while(std::next_permutation(p.begin(),p.begin()+N));
 Census c(std::string(argv[2])=="LF4",argv[4]);c.run(perms);
}
