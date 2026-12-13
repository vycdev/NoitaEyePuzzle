// Fast version of the same disjoint scheduling recurrence for large pools.
// Save one best cost per subset at each end. At most 136 distinct integer
// end coordinates can fall strictly after the start through the current end.
#include <iostream>
#include <vector>
#include <array>
#include <algorithm>
#include <cassert>
using namespace std;
struct Item {int j,k,i,cost;};
const int lengths[]={98,102,117,101,136,123,118,119,113};
int lower(const vector<Item> &a,bool reverse){
 struct Event{int begin,end,bit,cost;};
 vector<Event> events;
 for(auto &x:a){
  int i=x.k*1000000+x.i;
  int j=i+lengths[x.j];
  events.push_back({reverse?-j:i,reverse?-i:j,1<<x.j,x.cost});
 }
 sort(events.begin(),events.end(),[](auto &x,auto &y){return x.end<y.end;});
 vector<int> ends(1,-1000000000);
 array<int,512> dp[138];
 dp[0].fill(200000000);dp[0][0]=0;
 for(auto &x:events){
  if(ends.back()!=x.end){
   dp[ends.size()%138]=dp[(ends.size()-1)%138];
   ends.push_back(x.end);
  }
  int p=upper_bound(ends.begin(),ends.end(),x.begin)-ends.begin()-1;
  int now=ends.size()-1;
  assert(p>=0 && now-p<=136);
  int b=x.bit;
  for(int j=0;j<512;j+=b*2){
   auto *in=&dp[p%138][j],*out=&dp[now%138][j+b];
   for(int t=0;t<b;t++)out[t]=min(out[t],in[t]+x.cost);
  }
 }
 return dp[(ends.size()-1)%138][511];
}
int main(){
 int n;
 while(cin>>n){
  vector<Item> events(n);
  for(auto &x:events)cin>>x.k>>x.i>>x.j>>x.cost;
  int f=lower(events,false),r=lower(events,true);
  assert(f==r);cout<<f<<endl;
 }
}
