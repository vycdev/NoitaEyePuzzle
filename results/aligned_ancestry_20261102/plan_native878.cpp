#include <algorithm>
#include <numeric>
extern "C" void evaluate878(const int* base,int nb,const int* sites,int ns,const int* lens,const int* forks,int* roots,int* result){
 int p[1027],off[9];std::iota(p,p+1027,0);off[0]=0;for(int i=1;i<9;i++)off[i]=off[i-1]+lens[i-1];
 auto root=[&](int x){while(p[x]!=x){p[x]=p[p[x]];x=p[x];}return x;};
 auto join=[&](int a,int b){a=root(a);b=root(b);if(a!=b)p[std::max(a,b)]=std::min(a,b);};
 for(int k=0;k<nb;k++)join(base[2*k],base[2*k+1]);
 for(int k=0;k<ns;k++)join(off[sites[3*k]]+sites[3*k+2],off[sites[3*k+1]]+sites[3*k+2]);
 std::fill(result,result+7,0);result[6]=1;
 for(int i=0;i<9;i++)for(int j=i+1;j<9;j++){
  int f=forks[9*i+j],run=0;if(root(off[i]+f)==root(off[j]+f))result[6]=0;
  for(int t=f+1;t<std::min(lens[i],lens[j]);t++){
   bool eq=root(off[i]+t)==root(off[j]+t);run=eq?run+1:0;if(run>=24)result[6]=0;
   int d=t-f,b=d<=4?0:d<=8?1:d<=16?2:d<=32?3:d<=64?4:5;if(eq)result[b]++;
  }
 }
 for(int i=0;i<1027;i++)roots[i]=root(i);
}
#include <vector>
extern "C" void materialize878(const int* base,int nb,const int* input,int ns,const int* lens,const int* forks,int* accepted){
 std::vector<int> selected;int roots[1027],result[7];
 for(int k=0;k<ns;k++){
  selected.insert(selected.end(),input+3*k,input+3*k+3);
  evaluate878(base,nb,selected.data(),selected.size()/3,lens,forks,roots,result);
  accepted[k]=result[6];if(!result[6])selected.resize(selected.size()-3);
 }
}
