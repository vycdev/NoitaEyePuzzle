#include <algorithm>
#include <cstdint>
#include <cmath>
using namespace std;
extern "C" void transitive771(const double*r,const double*u,const int*tree,int maxh,double*out,int*spec,int64_t*counts){
 const int fs[]={2,5,9,20,24};int fidx[36];for(int z=0;z<36;z++)fidx[z]=find(fs,fs+5,tree[3*z+2])-fs;
 int labels[57][32][2][9];
 for(int t=0;t<=56;t++)for(int act=0;act<32;act++)for(int sep=0;sep<2;sep++){
  int g[9],n=9;for(int i=0;i<9;i++)g[i]=1<<i;
  bool change=true;while(change){change=false;for(int a=0;a<n&&!change;a++)for(int b=a+1;b<n;b++){
   bool must=false;for(int z=0;z<36;z++){int x=tree[3*z],y=tree[3*z+1];if(t<tree[3*z+2]&&(((g[a]>>x&1)&&(g[b]>>y&1))||((g[a]>>y&1)&&(g[b]>>x&1))))must=true;}
   if(must){g[a]|=g[b];for(int j=b+1;j<n;j++)g[j-1]=g[j];n--;change=true;break;}
  }}
  if(!sep){change=true;while(change){change=false;for(int a=0;a<n&&!change;a++)for(int b=a+1;b<n;b++){
   bool bad=false;for(int z=0;z<36;z++){int x=tree[3*z],y=tree[3*z+1];if((act>>fidx[z]&1)&&(((g[a]>>x&1)&&(g[b]>>y&1))||((g[a]>>y&1)&&(g[b]>>x&1))))bad=true;}
   if(!bad){g[a]|=g[b];for(int j=b+1;j<n;j++)g[j-1]=g[j];n--;change=true;break;}
  }}}
  for(int a=0;a<n;a++)for(int i=0;i<9;i++)if(g[a]>>i&1)labels[t][act][sep][i]=a;
 }
 fill(out,out+36,0);fill(spec,spec+21,-1);counts[0]=counts[1]=counts[2]=0;double best=-1,minTie=1e100,minDiff=1e100;
 int total=1;for(int j=0;j<5;j++)total*=maxh+1;
 for(int code=0;code<total;code++){int h[5],left=code;for(int j=0;j<5;j++){h[j]=left%(maxh+1);left/=maxh+1;}
  for(int phase=0;phase<24;phase++){int lab[57][9];for(int t=0;t<=56;t++){int act=0;for(int j=0;j<5;j++)if(t>=fs[j]&&t<=fs[j]+h[j])act|=1<<j;copy(labels[t][act][(t+phase)%24==0],labels[t][act][(t+phase)%24==0]+9,lab[t]);}
   double bins[4]={},var[4]={};int ties=0,diffs=36;bool valid=true;
   for(int z=0;z<36;z++){int i=tree[3*z],j=tree[3*z+1],f=tree[3*z+2],d=0,run=0;
    for(int t=f;t<=f+32;t++){int eq=lab[t][i]==lab[t][j];if(t==f&&eq){valid=false;break;}if(t>f){int lag=t-f,b=lag<=4?0:lag<=8?1:lag<=16?2:3;int db=d<=8?d:d<=12?9:d<=16?10:d<=24?11:12;double p=eq?r[db]:u[db];bins[b]+=p;var[b]+=p*(1-p);ties+=eq;diffs+=!eq;run=eq?run+1:0;if(run>=24){valid=false;break;}}d+=!eq;
    }if(!valid)break;
   }
   counts[0]++;if(!valid)continue;
   auto put=[&](int at){copy(bins,bins+4,out+12*at);copy(var,var+4,out+12*at+4);out[12*at+8]=ties;out[12*at+9]=diffs;for(int j=0;j<5;j++)spec[7*at+j]=h[j];spec[7*at+5]=24;spec[7*at+6]=phase;};
   if(bins[0]<=6&&bins[1]>=8){counts[1]++;if(bins[3]>best){best=bins[3];put(0);}}
   bool target=true;double want[]={4,11,17,34};for(int b=0;b<4;b++)if(abs(bins[b]-want[b])>2)target=false;
   if(target){counts[2]++;if(ties<minTie){minTie=ties;put(1);}if(diffs<minDiff){minDiff=diffs;put(2);}}
  }
 }
}
