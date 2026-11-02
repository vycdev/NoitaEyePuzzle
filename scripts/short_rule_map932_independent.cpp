// Independently written previous-occurrence partition counter; no face maps.
#include <algorithm>
#include <vector>
using namespace std;
struct CheckHit {int i,j,s,t,u,v,d,n,rich,literal;int f[83];};
static const int len[9]={98,102,117,101,136,123,118,119,113};
static const int off[9]={0,98,200,317,418,554,677,795,914};
static bool equivalent(const int* a,const int* b,int start,int other,int end,const vector<int>& pa,const vector<int>& pb){
 for(int x=start;x<end;x++){
  int y=other+x-start,dx=pa[x]>=start?x-pa[x]:0,dy=pb[y]>=other?y-pb[y]:0;
  if(dx!=dy)return false;
 }return true;
}
extern "C" int recount932(const int* input,int self,CheckHit* output,int capacity){
 vector<int> previous[9];int cut[9]={};
 for(int body=0;body<9;body++){
  int latest[83];fill(latest,latest+83,-1);previous[body].resize(len[body]);
  for(int x=0;x<len[body];x++){int face=input[off[body]+x];previous[body][x]=latest[face];latest[face]=x;}
  for(int earlier=0;earlier<body;earlier++){int k=0;while(k<min(len[earlier],len[body])&&input[off[earlier]+k]==input[off[body]+k])++k;cut[body]=max(cut[body],k);}
 }
 int found=0;
 for(int i=0;i<9;i++)for(int j=self?i:i+1;j<(self?i+1:9);j++){
  for(int delta=self?1:1-len[i];delta<len[j];delta++){
   int begin=max(cut[i],cut[j]-delta),stop=min(len[i],len[j]-delta);
   for(int start=begin;start+24<=stop;start++){
    int other=start+delta,end=start,unique=0,literal=0;
    while(end<stop){
     int b=end+delta,dx=previous[i][end]>=start?end-previous[i][end]:0,dy=previous[j][b]>=other?b-previous[j][b]:0;
     if(dx!=dy)break;
     unique+=dx==0;literal+=input[off[i]+end]==input[off[j]+b];end++;
    }
    int n=end-start;if(n<24||n-unique<3||literal*4>n)continue;
    if(start>begin&&equivalent(input+off[i],input+off[j],start-1,other-1,end,previous[i],previous[j]))continue;
    if(found==capacity)return -1;
    CheckHit h{};h.i=i;h.j=j;h.s=start;h.t=end;h.u=other;h.v=end+delta;h.d=delta;h.n=n;h.rich=n-unique;h.literal=literal;
    fill(h.f,h.f+83,-1);for(int x=start;x<end;x++)h.f[input[off[i]+x]]=input[off[j]+x+delta];output[found++]=h;
   }
  }
 }
 return found;
}
