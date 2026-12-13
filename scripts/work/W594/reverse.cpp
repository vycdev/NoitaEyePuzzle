// Independent inverse using right first, and a queue of packed states.
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <unordered_map>
#include <vector>
#include <string>
using namespace std;
struct Edge{int bit,prev;bool high;};
int main(){
    clock_t start=clock();
    int f[29],g[29],from[82],mate[82],bits[82]={},rev[82];
    for(int i=0;i<82;i++){from[i]=mate[i]=i;rev[i]=-1;}
    for(int &v:f) cin>>v;
    for(int &v:g) cin>>v;
    int m=0;
    for(int i=28;i>=0;i--){
        if(g[i]>=0){
            bits[i]=bits[g[i]]=1<<m++;
            mate[i]=g[i];mate[g[i]]=i;
            from[g[i]]=i;
        }
        if(f[i]>=0) rev[f[i]]=i;
    }
    assert(m==12);
    string id;
    for(int i=0;i<82;i++) id+=char(i);
    unordered_map<string,int> index={{id,0}};
    vector<string> left={id};
    vector<vector<Edge>> pred;
    vector<int> equal;
    for(size_t i=0;i<left.size();i++){
        auto p=left[i];
        vector<Edge> edges;
        int goal=0;
        for(int z=0;z<82;z++){
            int t=p.find(char(z));
            if(t!=z){
                if(t!=mate[z]) goal=-1;
                else goal|=bits[z];
            }
            if(rev[t]<0) continue;
            swap(p[t],p[rev[t]]);
            auto it=index.emplace(p,index.size());
            if(it.second) left.push_back(p);
            edges.push_back({bits[z],it.first->second,from[z]==z});
            swap(p[t],p[rev[t]]);
        }
        pred.push_back(edges);
        equal.push_back(goal);
    }
    assert(left.size()==110592);
    vector<bool> seen(110592*4096);
    using Word=unsigned long long;
    vector<Word> pending(seen.size()/64);
    vector<int> blocks={0};
    pending[0]=1;
    seen[0]=true;
    int count=1,processed=0;
    while(!blocks.empty()){
        int block=blocks.back();
        blocks.pop_back();
        Word t=pending[block];
        pending[block]=0;
        while(t){
            int node=64*block+__builtin_ctzll(t);
            t&=t-1;
            ++processed;
            int r=node/110592,l=node%110592;
            for(auto e:pred[l]){
                if(bool(r&e.bit)!=e.high) continue;
                int b=r^e.bit;
                if(equal[e.prev]==b){
                    assert(node==0);
                    continue;
                }
                int state=b*110592+e.prev;
                if(!seen[state]){
                    seen[state]=true;
                    if(!pending[state/64]) blocks.push_back(state/64);
                    pending[state/64]|=1ULL<<(state%64);
                    ++count;
                }
            }
            if(processed%1000000==0 && double(clock()-start)/CLOCKS_PER_SEC>890) return 1;
        }
    }
    assert(count==processed);
    cout<<count<<" "<<double(clock()-start)/CLOCKS_PER_SEC<<endl;
}
