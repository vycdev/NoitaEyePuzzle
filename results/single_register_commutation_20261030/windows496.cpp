// Independently coded finite-WORD kernel census, not the all-continuation test.
// Complete injective-bank, universally no-double transducers in each tiny cell.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <set>
#include <vector>
using namespace std;
int N,M,A;vector<int>out,nextstate;vector<vector<int>>rowtypes,choices;
uint64_t machines=0;array<uint64_t,11>alive{},firstfailure{};
void walk(int s,int t,int depth,array<int,5>&forward,array<int,5>&reverse){
 alive[depth]++;if(depth==10)return;
 for(int x=0;x<A;x++){
  int c=out[s*A+x],d=out[t*A+x];
  if((forward[c]!=-1&&forward[c]!=d)||(reverse[d]!=-1&&reverse[d]!=c)){firstfailure[depth+1]++;continue;}
  bool fresh=forward[c]==-1;if(fresh){forward[c]=d;reverse[d]=c;}
  walk(nextstate[s*A+x],nextstate[t*A+x],depth+1,forward,reverse);
  if(fresh){forward[c]=-1;reverse[d]=-1;}
 }
}
void tables(int k){
 if(k==N*A){machines++;for(int s=0;s<N;s++)for(int t=0;t<N;t++){
  array<int,5>f,r;f.fill(-1);r.fill(-1);walk(s,t,0,f,r);}return;}
 for(int t:choices[k]){nextstate[k]=t;tables(k+1);}
}
void outputs(int s){
 if(s<N){for(const auto&r:rowtypes){copy(r.begin(),r.end(),out.begin()+s*A);outputs(s+1);}return;}
 choices.assign(N*A,{});
 for(int u=0;u<N;u++)for(int x=0;x<A;x++){
  for(int t=0;t<N;t++)if(find(out.begin()+t*A,out.begin()+(t+1)*A,out[u*A+x])==out.begin()+(t+1)*A)choices[u*A+x].push_back(t);
  if(choices[u*A+x].empty())return;
 }
 tables(0);
}
int main(int argc,char**argv){
 if(argc!=4)return 2;N=stoi(argv[1]);M=stoi(argv[2]);A=stoi(argv[3]);if(N>4||M>5||A>3||A>M)return 2;
 out.resize(N*A);nextstate.resize(N*A);vector<int>v(M);iota(v.begin(),v.end(),0);set<vector<int>>r;
 do{r.insert(vector<int>(v.begin(),v.begin()+A));}while(next_permutation(v.begin(),v.end()));rowtypes.assign(r.begin(),r.end());outputs(0);
 cout<<"{\"states\":"<<N<<",\"outputs\":"<<M<<",\"inputs\":"<<A<<",\"machines\":"<<machines<<",\"surviving_pair_words_by_length\":[";
 for(int k=0;k<=10;k++){if(k)cout<<',';cout<<alive[k];}cout<<"],\"first_conflict_prefixes_by_length\":[";
 for(int k=0;k<=10;k++){if(k)cout<<',';cout<<firstfailure[k];}cout<<"]}\n";
}
