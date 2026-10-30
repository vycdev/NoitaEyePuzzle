// Task-owned literal simple-cycle reducer. Directed edge order is frozen601's order.
#include <iostream>
#include <vector>
#include <functional>
#include <algorithm>
struct Link {int from,to,begin,end,shift,label;};
int main(int argc,char**argv){
 long long cap=argc>1?std::stoll(argv[1]):20000000,visits=0;int bodies,n,total=0;bool capped=false;
 if(!(std::cin>>bodies>>n))return 1;std::vector<std::vector<Link>>links(bodies);
 for(int k=0;k<n;k++){int a,b,c,d,e,f,g;std::cin>>a>>b>>c>>d>>e>>f>>g;links[a].push_back({a,b,c,d,g,2*k});links[b].push_back({b,a,e,f,-g,2*k+1});}
 std::function<void(int,int,int,int,int,int,int,int,int)> extend;
 extend=[&](int firstbody,int body,int used,int shift,int begin,int end,int firstlink,int lastlink,int depth){
  if(++visits>cap){capped=true;return;}
  for(auto l:links[body]){
   if(l.label==(lastlink^1))continue;
   int left=std::max(begin,l.begin-shift),right=std::min(end,l.end-shift);if(left>=right)continue;
   if(l.to==firstbody){if(depth<8&&shift+l.shift==0&&firstlink<(l.label^1))total++;}
   else if(depth<7&&l.to>firstbody&&!(used&(1<<l.to)))extend(firstbody,l.to,used|(1<<l.to),shift+l.shift,left,right,firstlink,l.label,depth+1);
   if(capped||total>=70)return;
  }
 };
 for(int i=0;i<bodies&&total<70&&!capped;i++)for(auto l:links[i]){
  if(l.to>i)extend(i,l.to,(1<<i)|(1<<l.to),l.shift,l.begin,l.end,l.label,l.label,1);
  if(capped||total>=70)break;
 }
 std::cout<<total<<' '<<visits<<' '<<(capped?"UNKNOWN":total>=70?"AT_LEAST":"EXACT")<<'\n';
}
