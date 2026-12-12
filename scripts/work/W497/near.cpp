// Count Euler paths no farther than k. Cut branches using the L1 imbalance of
// the unused vertex multiset against the unconsumed suffix of the reference.
#include <iostream>
#include <vector>
#include <algorithm>
#include <cstdint>
using namespace std;
struct Search {
  vector<int> ref, adj[83];
  int edge[83][83]{}, extra[83]{}, cap;
  uint64_t visits=0, count=0;
  static constexpr uint64_t limit=200000000;
  void visit(int p,int i,int d,int debt){
    if (++visits > limit) return;
    if (i==int(ref.size())){
      if (p==ref.back()) ++count;
      return;
    }
    const int z=ref[i];
    for(int q:adj[p]){
      if(!edge[p][q]) continue;
      int diff=d+(q!=z);
      if(diff>cap) continue;
      int inc=debt+(extra[q]++>=0);
      inc-=(--extra[z]>=0);
      if(diff+inc<=cap){
        --edge[p][q];
        visit(q,i+1,diff,inc);
        ++edge[p][q];
      }
      --extra[q]; ++extra[z];
    }
  }
  void run(int n){
    for(int i=0,x;i<n;i++){
      cin>>x;
      if(i && !edge[ref.back()][x]++) adj[ref.back()].push_back(x);
      ref.push_back(x);
    }
    visit(ref.front(),1,0,0);
    cout<<visits<<" "<<(visits>limit?-1:int64_t(count))<<endl;
  }
};
int main(){
  int n,k;
  while(cin>>n>>k){
    Search s;
    s.cap=k;
    s.run(n);
  }
}
