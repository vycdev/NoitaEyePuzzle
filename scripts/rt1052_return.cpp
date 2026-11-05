// Independent A27 A4 first-return predictor, in physical positions.
// Scatter mass by previous letter and tracked-card position. No old actions.
#include <algorithm>
#include <array>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
int main(int argc,char**argv){
 constexpr int A=27,N=83; if(argc!=3)return 2;
 ifstream f(argv[1]);array<double,A> marginal{};for(auto&v:marginal)f>>v;
 int K;f>>K;if(K!=A)return 3;array<int,A>group;for(auto&v:group)f>>v;
 array<array<double,A>,A> transition;for(auto&r:transition)for(auto&v:r)f>>v;if(!f)return 4;
 // Stationary letter law of the pinned first-order transition matrix.
 array<double,A> stationary=marginal;
 for(int iter=0;iter<10000;iter++){
  array<double,A> next{};
  for(int g=0;g<A;g++)for(int a=0;a<A;a++)next[a]+=stationary[g]*transition[group[g]][a];
  double err=0;for(int a=0;a<A;a++)err=max(err,abs(next[a]-stationary[a]));stationary=next;if(err<1e-15)break;
 }
 vector<int>bank,other;for(int p=0;p<N;p++)(p<2*A&&p%2==0?bank:other).push_back(p);
 int lengths[9]={98,102,117,101,136,123,118,119,113},cuts[9]={24,24,24,5,9,5,20,20,20};
 ofstream out(argv[2],ios::binary);
 for(int x=0;x<A;x++)for(int k=0;k<A;k++){
  array<array<int,N>,A> move;array<int,A>reader;
  for(int a=0;a<A;a++){
   int b=(a+k)%A;reader[a]=2*b;array<int,N>inverse_rotation;iota(inverse_rotation.begin(),inverse_rotation.end(),0);
   if(b)for(int g=0;g<2;g++){
    const auto&positions=g?other:bank;int shift=g?3*b+x:b+x;int size=positions.size();
    for(int i=0;i<size;i++)inverse_rotation[positions[i]]=positions[((i-shift)%size+size)%size];
   }
   for(int p=0;p<N;p++)move[a][p]=(inverse_rotation[p]+N-1)%N;
  }
  array<array<double,N>,A> mass{},next{};
  for(int a=0;a<A;a++)mass[group[a]][move[a][reader[a]]]+=stationary[a];
  array<double,65> weighted{};
  for(int gap=1;gap<=135;gap++){
   for(auto&v:next)v.fill(0);double returned=0;
   // Mix before scatter so each new-letter row has one physical move.
   for(int a=0;a<A;a++)for(int p=0;p<N;p++){
    double value=0;for(int g=0;g<A;g++)value+=mass[g][p]*transition[g][a];
    if(p==reader[a])returned+=value;
    else next[group[a]][move[a][p]]+=value;
   }
   int opportunities=0;for(int b=0;b<9;b++)opportunities+=max(0,lengths[b]-cuts[b]-gap);
   weighted[min(gap-1,64)]+=returned*opportunities;mass=next;
  }
  double norm=accumulate(weighted.begin(),weighted.end(),0.0);
  for(auto&v:weighted)v=log(max(v/norm,1e-15));out.write((char*)weighted.data(),65*sizeof(double));
 }
 cerr<<"independent A4 A27 roots729 gaps135 complete\n";
}
