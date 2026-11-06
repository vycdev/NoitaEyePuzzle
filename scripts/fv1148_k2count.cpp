// Certified upper bound for the full GL6(F5) first49 expectation.
// Enumerate every independent pair of inverse-free forward high-digit rows.
// No averaged reach or random-matrix sampling enters this bound.
#include <array>
#include <vector>
#include <iostream>
#include <chrono>
using namespace std;
int main(){
 constexpr int V=15625,W=12;vector<array<int,6>> rows(V);vector<array<unsigned long long,W>> masks(V);vector<array<int,4>> multiples(V);
 vector<array<int,6>> source;
 for(int a=0;a<27;a++)for(int b=0;b<27;b++)source.push_back({a/25,a/5%5,a%5,b/25,b/5%5,b%5});
 for(int v=1;v<V;v++){
  int z=v;for(int j=0;j<6;j++){rows[v][j]=z%5;z/=5;}
  masks[v].fill(0);
  for(int i=0;i<729;i++){int s=0;for(int j=0;j<6;j++)s+=rows[v][j]*source[i][j];if(s%5==4)masks[v][i/64]|=1ULL<<(i%64);}
  for(int a=1;a<5;a++){int w=0,p=1;for(int j=0;j<6;j++){w+=(a*rows[v][j]%5)*p;p*=5;}multiples[v][a-1]=w;}
 }
 array<unsigned long long,730> hist{};unsigned long long pairs=0;
 for(int v=1;v<V;v++)for(int w=v+1;w<V;w++){
  bool dep=false;for(int u:multiples[v])if(w==u)dep=true;if(dep)continue;
  int bad=0;for(int j=0;j<W;j++)bad+=__builtin_popcountll(masks[v][j]|masks[w][j]);hist[729-bad]+=2;pairs+=2;
 }
 cout<<"{\"ordered_independent_pairs\":"<<pairs<<",\"histogram\":{";bool first=true;
 for(int r=0;r<=729;r++)if(hist[r]){if(!first)cout<<",";first=false;cout<<"\""<<r<<"\":"<<hist[r];}cout<<"}}\n";
}
