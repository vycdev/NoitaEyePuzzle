// Direct exhaustive-start port of the independently sealed Python detector.
#pragma once
#include <algorithm>
#include <array>
#include <vector>
struct Passage {int i,j,s,t,len,strength,eq;std::array<int,83> f;};
std::vector<Passage> detect_independent(const std::vector<std::vector<int>>&b){
 std::vector<int>cut(b.size());for(int i=0;i<(int)b.size();i++)for(int j=0;j<i;j++){int k=0;while(k<(int)std::min(b[i].size(),b[j].size())&&b[i][k]==b[j][k])k++;cut[i]=std::max(cut[i],k);}
 std::vector<Passage> out;
 for(int i=0;i<(int)b.size();i++)for(int j=i+1;j<(int)b.size();j++)for(int s=cut[i];s+24<=(int)b[i].size();s++)for(int t=cut[j];t+24<=(int)b[j].size();t++){
  std::array<int,83>f,g;f.fill(-1);g.fill(-1);int k=0,d=0,eq=0;
  while(s+k<(int)b[i].size()&&t+k<(int)b[j].size()){
   int x=b[i][s+k],y=b[j][t+k];if((f[x]>=0&&f[x]!=y)||(g[y]>=0&&g[y]!=x))break;
   if(f[x]<0)d++;f[x]=y;g[y]=x;eq+=x==y;k++;
  }
  if(k<24||k-d<3||4*eq>k)continue;
  if(s>cut[i]&&t>cut[j]){int x=b[i][s-1],y=b[j][t-1];if((f[x]<0||f[x]==y)&&(g[y]<0||g[y]==x))continue;}
  out.push_back({i,j,s,t,k,k-d,eq,f});
 }
 return out;
}
