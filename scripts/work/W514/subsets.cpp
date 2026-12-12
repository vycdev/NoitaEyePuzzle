// Independent traversal by feasible question subsets, without merging
// states. Grade only leaves able to improve the incumbent by hit sums.
#include <bitset>
#include <vector>
#include <cstdio>
#include <algorithm>
#include <cassert>
using namespace std;
using Lost=bitset<240>;
struct Test{
    int id;
    Lost misses;
    vector<int> hits;
};
vector<Test> tests;
vector<int> packet,chosen,win[13],largest[13],seen;
int best[13]={};
long long calls=0,evaluated=0,bySize[241]={};
vector<vector<int>> nines;
void visit(const Lost& lost,int upper,int start){
    calls++;
    bySize[chosen.size()]++;
    if(chosen.size()==9)nines.push_back(chosen);
    int n=lost.count();
    if(chosen.size()>largest[n].size())largest[n]=chosen;
    if(upper>best[n]){
        int hits=0;
        ++evaluated;
        for(int k:chosen)for(int x:tests[k].hits)
            if(!lost[packet[x]]&&seen[x]!=evaluated){
                seen[x]=evaluated;
                ++hits;
            }
        if(hits>best[n]){
            best[n]=hits;
            win[n]=chosen;
        }
    }
    for(int k=start;k<tests.size();k++){
        const auto& t=tests[k];
        Lost u=lost|t.misses;
        if(u.count()>12)continue;
        chosen.push_back(k);
        visit(u,upper+t.hits.size(),k+1);
        chosen.pop_back();
    }
}
int read(){int v;assert(scanf("%d",&v)==1);return v;}
void print(const vector<int>& x){
    printf(" %zu",x.size());
    for(int k:x)printf(" %d",tests[k].id);
}
int main(){
    for(int i=0;i<240;i++)packet.insert(packet.end(),read(),i);
    seen.resize(packet.size());
    tests.resize(read());
    for(auto& t:tests){
        t.id=read();
        for(int i=read();i;i--)t.misses.set(read());
        t.hits.resize(read());
        for(int& x:t.hits)x=read();
    }
    stable_sort(tests.begin(),tests.end(),[](auto& a,auto& b){
        return a.misses.count()>b.misses.count();});
    visit(Lost(),0,0);
    printf("%lld %lld\n",calls,evaluated);
    for(int i=0;i<=12;i++){
        if(i&&best[i-1]>best[i])best[i]=best[i-1],win[i]=win[i-1];
        if(i&&largest[i-1].size()>largest[i].size())largest[i]=largest[i-1];
        printf("%d",best[i]);
        print(win[i]);print(largest[i]);puts("");
    }

    for(long long v:bySize)printf(" %lld",v);
    puts("");
    for(auto& nine:nines){print(nine);puts("");}
}
