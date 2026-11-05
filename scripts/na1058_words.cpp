// Label-invariant short-word certificates for the Noita puzzle's partial maps.
#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;
using Map=array<int,83>;
int N,M; vector<Map> gen; long long visited[5]={},ordinary=0,commbad=0;
vector<int> firstword,firstcomm; Map firstmap{},commmap{};
Map follow_map(const Map&a,const Map&b){Map c;c.fill(-1);for(int i=0;i<N;i++)if(a[i]>=0)c[i]=b[a[i]];return c;}
void dfs(const Map& f,vector<int>&w,int left){
 if(!w.empty()){
  visited[w.size()]++;int fixed=0,moved=0,domain=0;
  for(int i=0;i<N;i++)if(f[i]>=0){domain++;if(f[i]==i)fixed++;else moved++;}
  if(fixed>=2&&moved){ordinary++;if(firstword.empty()){firstword=w;firstmap=f;}}
  if(domain<3)return;
 }
 if(!left)return;
 for(int j=0;j<(int)gen.size();j++){w.push_back(j);dfs(follow_map(f,gen[j]),w,left-1);w.pop_back();}
}
void emit(const vector<int>&w,const Map&f){
 cout<<"{\"word\":[";for(int i=0;i<(int)w.size();i++){if(i)cout<<",";cout<<w[i];}
 cout<<"],\"arrows\":[";bool comma=false;
 if(!w.empty())for(int i=0;i<N;i++)if(f[i]>=0){if(comma)cout<<",";comma=true;cout<<"["<<i<<","<<f[i]<<"]";}
 cout<<"]}";
}
int main(int argc,char**argv){
 if(argc!=2)return 2;ifstream in(argv[1]);in>>N>>M;if(N<2||N>83||M<1)return 3;
 for(int j=0;j<M;j++){
  Map f,g;f.fill(-1);g.fill(-1);
  for(int i=0;i<N;i++){in>>f[i];if(f[i]>=0){if(f[i]>=N||g[f[i]]>=0)return 4;g[f[i]]=i;}}
  gen.push_back(f);gen.push_back(g);
 }
 Map identity;identity.fill(-1);for(int i=0;i<N;i++)identity[i]=i;
 vector<int>w;dfs(identity,w,4);
 for(int a=0;a<(int)gen.size();a++)for(int b=0;b<(int)gen.size();b++){
  vector<int> v={a,b,a^1,b^1};Map f=identity;
  for(int k:v)f=follow_map(f,gen[k]);int fixed=0,moved=0;
  for(int i=0;i<N;i++)if(f[i]>=0){if(f[i]==i)fixed++;else moved++;}
  if(fixed&&moved){commbad++;if(firstcomm.empty()){firstcomm=v;commmap=f;}}
 }
 cout<<"{\"words_visited_by_length\":[";for(int i=1;i<=4;i++){if(i>1)cout<<",";cout<<visited[i];}
 cout<<"],\"two_fixed_moved_words\":"<<ordinary<<",\"fixed_moved_commutators\":"<<commbad<<",\"ordinary_certificate\":";
 emit(firstword,firstmap);cout<<",\"commutator_certificate\":";emit(firstcomm,commmap);cout<<"}\n";
}
