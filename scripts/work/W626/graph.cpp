#include <algorithm>
#include <cassert>
#include <vector>
using namespace std;

// Each edge emits one token. All reachable edge origins are valid starts.
struct Edge{int label,dst;};
struct Graph{
    vector<vector<Edge>> links;
    const int *y;
    int m,depth=0,first[150];
    long long visits=0;
    int held[150]={};
    void walk(int v,int j){
        ++visits;
        for(auto e:links[v]){
            if(first[j]!=j && held[first[j]]!=e.label)continue;
            held[j]=e.label;
            depth=max(depth,j+1);
            if(depth<m)walk(e.dst,j+1);
            if(depth==m)return;
        }
    }
};
extern "C" int graph(int n,int *code,int m,int *y,long long *stats){
    Graph g;
    g.m=m;
    for(int j=0;j<m;j++)g.first[j]=int(find(y,y+j,y[j])-y);
    g.links.emplace_back();
    int dest=0;
    while(n--){
        int q=*code++;
        vector<Edge> root;
        while(q--){
            int size=*code++;
            if(!size){
                root.insert(root.end(),g.links[dest].begin(),g.links[dest].end());
                continue;
            }
            int v=dest;
            for(int j=0;j<size-1;j++){
                g.links.push_back({{*code++,v}});
                v=int(g.links.size())-1;
            }
            root.push_back({*code++,v});
        }
        dest=int(g.links.size());
        g.links.push_back(std::move(root));
    }
    for(int i=1;i<(int)g.links.size() && g.depth<m;i++)g.walk(i,0);
    stats[0]=g.visits;stats[1]=g.depth;
    return g.depth==m;
}
