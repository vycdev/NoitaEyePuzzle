#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>
// Foreign-function entry point: no IO, workers, or hidden global RNG.
extern "C" int sample747(int A,int N,int nv,const double* logp,const int* group,const int* starts,const int* neq,int ne,int sweeps,uint64_t seed,int* out,const int* nocopy,int nc){
 std::vector<std::vector<int>> sites(nv),terms(nv),bad(nv),checks(nv);
 for(int p=0;p<N;p++)sites[group[p]].push_back(p);
 for(int z=0;z<ne;z++){int a=neq[2*z],b=neq[2*z+1];if(a==b)return -1;bad[a].push_back(b);bad[b].push_back(a);}
 for(int c=0;c<nc;c++)for(int j=0;j<48;j++)checks[group[nocopy[48*c+j]]].push_back(c);
 for(auto &v:checks){std::sort(v.begin(),v.end());v.erase(std::unique(v.begin(),v.end()),v.end());}
 for(int i=0;i<nv;i++){
  for(int p:sites[i])for(int t=p;t<std::min(N,p+4)&&starts[t]==starts[p];t++)terms[i].push_back(t);
  std::sort(terms[i].begin(),terms[i].end());terms[i].erase(std::unique(terms[i].begin(),terms[i].end()),terms[i].end());
 }
 auto rand=[&](){seed+=0x9e3779b97f4a7c15ULL;uint64_t z=seed;z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;z=(z^(z>>27))*0x94d049bb133111ebULL;return (z^(z>>31));};
 std::vector<int> val(nv,-1);
 auto copy24=[&](int c){for(int j=0;j<24;j++)if(out[nocopy[48*c+2*j]]!=out[nocopy[48*c+2*j+1]])return false;return true;};
 bool ready=false;
 for(int init=0;init<1000&&!ready;init++){
  std::fill(val.begin(),val.end(),-1);
  for(int i=0;i<nv;i++){
   int a=rand()%A;
   for(int k=0;k<A;k++){bool legal=true;for(int j:bad[i])if(val[j]==a)legal=false;if(legal)break;a=(a+1)%A;}
   val[i]=a;for(int p:sites[i])out[p]=a;
  }
  ready=true;for(int c=0;c<nc;c++)if(copy24(c)){ready=false;break;}
 }
 if(!ready)return -3;
 double w[83];int space=A-1;
 for(int sweep=0;sweep<sweeps;sweep++)for(int i=0;i<nv;i++){
  double top=-1e300;
  for(int a=0;a<A;a++){
   bool legal=true;for(int j:bad[i])if(val[j]==a)legal=false;
   if(!legal){w[a]=-1e300;continue;}
   for(int p:sites[i])out[p]=a;
   for(int c:checks[i])if(copy24(c)){legal=false;break;}
   if(!legal){w[a]=-1e300;continue;}
   double score=0;
   for(int t:terms[i]){int base=starts[t],b0=t-3>=base?out[t-3]:space,b1=t-2>=base?out[t-2]:space,b2=t-1>=base?out[t-1]:space;score+=logp[((b0*A+b1)*A+b2)*A+out[t]];}
   w[a]=score;top=std::max(top,score);
  }
  double total=0;for(int a=0;a<A;a++){w[a]=std::exp(w[a]-top);total+=w[a];}
  double x=(rand()>>11)*0x1.0p-53*total;int a=0;
  while(a+1<A&&x>=w[a]){x-=w[a];a++;}
  val[i]=a;for(int p:sites[i])out[p]=a;
 }
 for(int z=0;z<ne;z++)if(val[neq[2*z]]==val[neq[2*z+1]])return -2;
 return 0;
}
