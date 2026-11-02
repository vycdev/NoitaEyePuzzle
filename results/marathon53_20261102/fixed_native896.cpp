#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
extern "C" int codec759(const int* input,int n,const int* deck,const int* read,const int* action,const int* shuffle,int A,int delay,int kind,int physical,int* out){
 int D[83],pos[83],q[16],inv[31][83];copy(deck,deck+83,D);fill(q,q+16,-1);
 for(int p=0;p<83;p++)pos[deck[p]]=p;
 if(physical)for(int a=0;a<=A;a++){const int* U=a==A?shuffle:action+83*a;for(int p=0;p<83;p++)inv[a][U[p]]=p;}
 for(int t=0;t<n;t++){
  int shift=0;for(int j=0;j<delay;j++)if(q[j]>=0)shift+=q[j]+1;
  auto site=[&](int a){return kind==1?2*((a+shift)%41):kind==2?read[(a+shift)%A]:read[a];};
  int a=input[t];if(physical){a=-1;for(int z=0;z<A;z++)if(pos[input[t]]==site(z)){a=z;break;}}
  if(a<0||a>=A)return t+1;out[t]=physical?a:D[site(a)];int old=delay?q[0]:a;
  if(physical){int k=old<0?A:old;for(int c=0;c<83;c++)pos[c]=inv[k][pos[c]];}
  else{const int* U=old<0?shuffle:action+83*old;int next[83];for(int p=0;p<83;p++)next[p]=D[U[p]];copy(next,next+83,D);}
  if(delay){for(int j=1;j<delay;j++)q[j-1]=q[j];q[delay-1]=a;}
 }return 0;
}
// Each no24 clause forbids conjunction of 24 equalities between class variables.
extern "C" int samplefixed896(int A,int Q,const int* fixed,const int* ids,const int* body_start,const int* body_len,const int* forks,int nf,const int* clauses,int nc,const double* logp,uint64_t seed,int* values){
 mt19937_64 rng(seed);uniform_real_distribution<double> uni(0,1);int B=A;
 vector<vector<int>> inequality(Q),constraints(Q),factors(Q);vector<array<int,4>> windows;
 for(int k=0;k<nf;k++){int x=forks[2*k],y=forks[2*k+1];if(x==y)return -1;inequality[x].push_back(y);inequality[y].push_back(x);}
 for(int c=0;c<nc;c++){vector<int> seen;for(int z=0;z<48;z++)seen.push_back(clauses[48*c+z]);sort(seen.begin(),seen.end());seen.erase(unique(seen.begin(),seen.end()),seen.end());for(int x:seen)constraints[x].push_back(c);}
 for(int b=0;b<9;b++)for(int t=0;t<body_len[b];t++){
  array<int,4> w;for(int k=0;k<4;k++)w[k]=t-3+k<0?-1:ids[body_start[b]+t-3+k];int index=windows.size();windows.push_back(w);auto s=w;sort(s.begin(),s.end());int prev=-2;for(int x:s)if(x>=0&&x!=prev){factors[x].push_back(index);prev=x;}
 }
 auto legal=[&](int g){for(int x:inequality[g])if(values[x]==values[g])return false;for(int c:constraints[g]){bool all=true;for(int z=0;z<24;z++)if(values[clauses[48*c+2*z]]!=values[clauses[48*c+2*z+1]]){all=false;break;}if(all)return false;}return true;};
 bool good=false;for(int attempt=0;attempt<1000&&!good;attempt++){for(int g=0;g<Q;g++)values[g]=fixed[g]>=0?fixed[g]:rng()%A;good=true;for(int g=0;g<Q;g++)if(!legal(g)){good=false;break;}}if(!good)return -2;
 for(int sweep=0;sweep<32;sweep++)for(int g=0;g<Q;g++){
  if(fixed[g]>=0)continue;
  double ll[30],maxll=-1e300;
  for(int a=0;a<A;a++){values[g]=a;if(!legal(g)){ll[a]=-1e300;continue;}double v=0;for(int f:factors[g]){int index=0;for(int x:windows[f])index=index*B+(x<0?A-1:values[x]);v+=logp[index];}ll[a]=v;maxll=max(maxll,v);}
  if(maxll<-1e290)return -3;double total=0;for(int a=0;a<A;a++){ll[a]=exp(ll[a]-maxll);total+=ll[a];}double u=uni(rng)*total;int a=0;for(;a<A-1&&u>=ll[a];a++)u-=ll[a];values[g]=a;
 }return 0;
}
