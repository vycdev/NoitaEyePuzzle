// One serial numerical worker. JSON adapter avoids any third-party C++ dependency.
#include <array>
#include <vector>
#include <fstream>
#include <iostream>
#include <random>
#include <numeric>
#include <string>
#include <cmath>
using namespace std;
int main(int argc,char**argv){
 // The Python launcher serializes the flat text input before invocation.
 ifstream f(string(argv[1])+".flat");ofstream o(argv[2]);int J;f>>J;o<<"[";
 for(int j=0;j<J;j++){
  string id,lang;int A,d,book,draws,hsize;unsigned seed;f>>id>>A>>d>>book>>lang>>draws>>seed>>hsize;
  vector<double> counts(A),hist(hsize);for(auto&v:counts)f>>v;for(auto&v:hist)f>>v;
  mt19937 gen(seed);discrete_distribution<int> letter(counts.begin(),counts.end()),duration(hist.begin(),hist.end());
  array<long long,64>hits{};double sums[3]={},squares[3]={};
  for(int draw=0;draw<draws;draw++){
   int K=duration(gen);array<int,83>L,R; iota(L.begin(),L.end(),0);iota(R.begin(),R.end(),0);vector<int>lq(d,-1),rq(d,-1);int early=0,late=0,total=0;
   for(int t=0;t<=64;t++){
    int a,b;if(t<K){do{a=letter(gen);b=letter(gen);}while(a==b);}else a=b=letter(gen);
    int lsum=0,rsum=0;for(int x:lq)lsum+=x<0?0:x+1;for(int x:rq)rsum+=x<0?0:x+1;
    bool eq=L[2*((a+lsum)%41)]==R[2*((b+rsum)%41)];
    if(t>0&&eq){hits[t-1]++;if(t<=4)early++;if(t>=5&&t<=8)late++;if(t<=32)total++;}
    auto update=[](array<int,83>&deck,vector<int>&queue,int input){int old=queue[0];array<int,83>v;for(int i=0;i<83;i++)v[i]=deck[(i+1)%83];
     if(old>=0)for(int rail=0;rail<2;rail++)swap(v[2*old+rail],v[2*((old+1)%41)+rail]);deck=v;for(int i=0;i<(int)queue.size()-1;i++)queue[i]=queue[i+1];queue.back()=input;};
    update(L,lq,a);update(R,rq,b);
   }
   double z[3]={early/4.,late/4.,36.*total};for(int zidx=0;zidx<3;zidx++){sums[zidx]+=z[zidx];squares[zidx]+=z[zidx]*z[zidx];}
  }
  if(j)o<<",";o<<"{\"id\":\""<<id<<"\",\"book\":"<<book<<",\"language\":\""<<lang<<"\",\"draws\":"<<draws<<",\"lag\":[";o.precision(17);for(int t=0;t<64;t++){if(t)o<<",";o<<double(hits[t])/draws;}o<<"],\"mean_standard_errors\":[";
  for(int i=0;i<3;i++){if(i)o<<",";o<<sqrt(max(0.,(squares[i]-sums[i]*sums[i]/draws)/(draws-1)/draws));}o<<"]}";
 }o<<"]\n";
}
