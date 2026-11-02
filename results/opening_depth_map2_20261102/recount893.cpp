// Independent enumeration of starts + maximal forward matches, then graph BFS.
// No gram indexing, production window merger, or union-find.
#include <algorithm>
#include <queue>
#include <vector>
extern "C" int recount893(const int* text,const int* lengths,const int* cuts,
                          const int* groups,int* windows,int capacity,int* metrics){
 int off[10]={};for(int i=0;i<9;i++)off[i+1]=off[i]+lengths[i];
 std::vector<std::vector<int>> graph(off[9]);int nw=0;
 for(int a=0;a<9;a++)for(int b=a+1;b<9;b++){
  int cut=cuts[a*9+b];
  for(int i=cut;i+24<=lengths[a];i++)for(int j=cut;j+24<=lengths[b];j++){
   if(i>cut && j>cut && text[off[a]+i-1]==text[off[b]+j-1])continue;
   int len=0;while(i+len<lengths[a] && j+len<lengths[b] && text[off[a]+i+len]==text[off[b]+j+len])len++;
   if(len<24)continue;
   if(nw>=capacity)return -1;
   int* w=windows+5*nw++;w[0]=a;w[1]=b;w[2]=i;w[3]=j;w[4]=len;
   for(int t=0;t<len;t++){int x=off[a]+i+t,y=off[b]+j+t;graph[x].push_back(y);graph[y].push_back(x);}
  }
 }
 std::fill(metrics,metrics+1100,0);metrics[0]=nw;
 std::vector<bool> seen(off[9],false);bool used[9]={};bool confined=true;
 for(int x=0;x<off[9];x++)if(!graph[x].empty()&&!seen[x]){
  std::queue<int> q;q.push(x);seen[x]=true;int size=0,group=-1;
  while(!q.empty()){
   int y=q.front();q.pop();size++;
   int b=std::upper_bound(off,off+10,y)-off-1;used[b]=true;
   if(group<0)group=groups[b];else if(group!=groups[b])confined=false;
   for(int z:graph[y])if(!seen[z]){seen[z]=true;q.push(z);}
  }
  metrics[1]+=size;metrics[2]++;metrics[3]=std::max(metrics[3],size);metrics[10+size]++;
 }
 for(bool u:used)metrics[4]+=!u;metrics[5]=confined;
 return nw;
}
