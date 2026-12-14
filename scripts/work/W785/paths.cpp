// Two finite searches for <=3 deleted edges resolving a list of obligations.
// Each obligation needs at least one pair of vertices disconnected.
#include <algorithm>
#include <vector>
#include <cassert>
#include <utility>
#include <numeric>
using namespace std;
namespace {
using Pair=pair<int,int>;
struct Instance{
    vector<Pair> edges;
    vector<vector<Pair>> require;
    vector<vector<Pair>> adjacency; // (other endpoint, edge)
    vector<char> removed;
    Instance(int n,int m,const int *e,int k,const int *w):adjacency(n),removed(m){
        for(int i=0;i<m;i++){
            int u=*e++,v=*e++;
            edges.emplace_back(u,v);
            adjacency[u].emplace_back(v,i);
            adjacency[v].emplace_back(u,i);
        }
        for(int i=0;i<k;i++){
            int len=*w++;
            vector<Pair> cells;
            while(len--){
                int u=*w++,v=*w++;
                cells.emplace_back(u,v);
            }
            require.push_back(cells);
        }
    }
};

// Depth first, prove a remaining obligation with a spanning forest.
// Record one branch for each tree edge in the union of its paths.
struct Forest:Instance {
    using Instance::Instance;
    bool solve(int budget){
        int n=adjacency.size();
        vector<int> par(n,-1),link(n),root(n),depth(n),todo;
        for(int i=0;i<n;i++) if(par[i]<0){
            todo.push_back(i);root[i]=par[i]=i;
            while(!todo.empty()){
                int v=todo.back();todo.pop_back();
                for(auto [u,id]:adjacency[v]) if(!removed[id] && par[u]<0){
                    par[u]=v;link[u]=id;root[u]=i;depth[u]=depth[v]+1;todo.push_back(u);
                }
            }
        }
        for(const auto &span:require){
            bool split=false;
            for(auto [u,v]:span) if(root[u]!=root[v]){split=true;break;}
            if(split) continue;
            if(!budget) return false;
            vector<char> seen(edges.size());
            for(auto [u,v]:span) while(u!=v){
                if(depth[u]<depth[v]) swap(u,v);
                int id=link[u];u=par[u];
                if(seen[id]) continue;
                seen[id]=removed[id]=true;
                if(solve(budget-1)) return true;
                removed[id]=false;
            }
            return false;
        }
        return true;
    }
};

// Incrementally learn clauses from shortest surviving paths. A complete
// cover of current clauses is checked against the graph and may add new
// clauses. Each clause excludes the entire current deletion choice.
struct Clauses:Instance {
    using Instance::Instance;
    vector<vector<int>> clauses;
    bool path(int a,int b,vector<int>& support){
        vector<int> parent(adjacency.size(),-1),link(adjacency.size()),queue={a};
        parent[a]=a;
        for(size_t i=0;i<queue.size();i++){
            int v=queue[i];
            for(auto [u,id]:adjacency[v]) if(!removed[id] && parent[u]<0){
                parent[u]=v;link[u]=id;
                if(u==b){
                    while(u!=a){ support.push_back(link[u]);u=parent[u]; }
                    return true;
                }
                queue.push_back(u);
            }
        }
        return false;
    }
    bool check(){
        for(const auto &span:require){
            vector<int> support;
            bool linked=true;
            for(auto [u,v]:span) if(!path(u,v,support)){linked=false;break;}
            if(!linked) continue;
            sort(support.begin(),support.end());
            support.erase(unique(support.begin(),support.end()),support.end());
            clauses.push_back(support);
            return false;
        }
        return true;
    }
    bool visit(int budget){
        int best=-1;
        for(int i=0;i<int(clauses.size());i++){
            bool hit=false;
            for(int id:clauses[i]) if(removed[id]){hit=true;break;}
            if(!hit && (best==-1 || clauses[i].size()<clauses[best].size())) best=i;
        }
        if(best==-1){
            if(check()) return true;
            best=int(clauses.size())-1;
        }
        if(!budget) return false;
        auto options=clauses[best];
        for(int id:options){
            removed[id]=true;
            if(visit(budget-1)) return true;
            removed[id]=false;
        }
        return false;
    }
};
}
extern "C" int threshold(int n,int m,const int *links,int k,const int *spans,int which){
    if(which) return Clauses(n,m,links,k,spans).visit(3);
    return Forest(n,m,links,k,spans).solve(3);
}
