// Anonymous partial-copy bounds. Precompute row feasibility, use monotonicity,
// enumerate every surviving subset, counting each physical pair once.
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
constexpr int N=83;
using Map=array<int,N>;
using Set=bitset<256>;
using Wire=vector<vector<int>>;
int get(){
    int v;
    cin>>v;
    assert(cin);
    return v;
}
Wire packet(){
    Wire rows(9);
    for(auto &row:rows){
        row.resize(get());
        for(int &v:row) v=get();
    }
    return rows;
}
struct Cell{int a,t,b,u;};
struct Edge{int a,b;const Map *f,*g;};
struct Arc{int v;const Map *f;};
using Adj=array<vector<Arc>,N>;

bool vector_check(const vector<Edge>& edges){
    Adj adj;
    for(auto e:edges){
        adj[e.a].push_back({e.b,e.f});
        adj[e.b].push_back({e.a,e.g});
    }
    array<bool,N> visited{};
    Map image[N];
    for(int r=0;r<N;r++){
        if(visited[r] || adj[r].empty()) continue;
        vector<int> order{r};
        visited[r]=true;
        bitset<N> possible;
        possible.set();
        for(int x=0;x<N;x++) image[r][x]=x;
        for(size_t j=0;j<order.size();j++){
            int u=order[j];
            for(auto arc:adj[u]){
                int v=arc.v;
                const Map& f=*arc.f;
                if(!visited[v]){
                    for(int x=0;x<N;x++) image[v][x]=f[image[u][x]];
                    order.push_back(v);
                    visited[v]=true;
                }else{
                    for(int x=0;x<N;x++)
                        if(f[image[u][x]]!=image[v][x]) possible.reset(x);
                }
            }
        }
        bool found=false;
        for(int x=0;x<N && !found;x++) if(possible[x]){
            bitset<N> used;
            for(int u:order) used.set(image[u][x]);
            found=used.count()==order.size();
        }
        if(!found) return false;
    }
    return true;
}

bool scalar_check(const vector<Edge>& edges){
    // No precomputed adjacency. Propagate in reverse physical comparison order.
    bitset<N> remaining;
    for(auto e:edges){
        remaining.set(e.a);
        remaining.set(e.b);
    }
    for(int root=N-1;root>=0;root--) if(remaining[root]){
        bool found=false;
        for(int x=N-1;x>=0 && !found;x--){
            Map values;
            values.fill(-1);
            bitset<N> used;
            used.set(x);
            values[root]=x;
            bool ok=true,change=true;
            while(ok && change){
                change=false;
                for(auto it=edges.rbegin();it!=edges.rend();it++){
                    int u=it->a,v=it->b;
                    auto f=it->f;
                    if(values[u]<0){
                        swap(u,v);
                        f=it->g;
                    }
                    if(values[u]<0) continue;
                    int z=(*f)[values[u]];
                    if(values[v]<0 && !used[z]){
                        values[v]=z;
                        used.set(z);
                        change=true;
                    }else if(values[v]!=z){
                        ok=false;
                        break;
                    }
                }
            }
            if(ok){
                found=true;
                for(int v=0;v<N;v++) if(values[v]>=0) remaining.reset(v);
            }
        }
        if(!found) return false;
    }
    return true;
}

struct Group{
    int n,m;
    vector<Cell> cells;
    vector<Set> masks;
    vector<pair<int,int>> pairs;
    vector<int> panels;
    Group(){
        n=get();m=get();
        assert(n<16 && m<=256);
        for(int j=0;j<m;j++) cells.push_back({get(),get(),get(),get()});
        for(int i=0;i<n;i++){
            int count=get();
            Set s;
            while(count--) s.set(get());
            masks.push_back(s);
            int k=0;
            while(!s[k]) k++;
            pairs.emplace_back(cells[k].a,cells[k].b);
        }
        int p=get();
        while(p--) panels.push_back(get());
    }
};
using Tables=array<array<Map,135>,10>;
Tables forward_map,inverse_map;
using Phase=array<int,9>;

bool compatible(const Group &grp,const Wire& w,const Phase& phases,Set chosen){
    vector<Edge> edges;
    vector<Map> f(grp.m),g(grp.m);
    for(int k=0;k<grp.m;k++) if(chosen[k]){
        auto [i,t,j,u]=grp.cells[k];
        int a=phases[i],b=phases[j];
        for(int x=0;x<N;x++){
            f[k][x]=forward_map[b][u][inverse_map[a][t][x]];
            g[k][x]=forward_map[a][t][inverse_map[b][u][x]];
        }
        edges.push_back({w[i][t],w[j][u],&f[k],&g[k]});
    }
    bool ok=vector_check(edges);
    assert(ok==scalar_check(edges));
    return ok;
}

struct Result{
    int max_cells=0,max_rows=0;
    void record(int cells,int rows){
        max_cells=max(max_cells,cells);
        max_rows=max(max_rows,rows);
    }
};

template <typename Predicate>
Result subsets(const vector<Set>& masks,int alive,Predicate test){
    Result out;
    for(int sub=alive;sub;sub=(sub-1)&alive){
        Set s;
        for(int bits=sub;bits;bits&=bits-1) s|=masks[__builtin_ctz(bits)];
        if(test(s)) out.record(s.count(),__builtin_popcount(sub));
    }
    return out;
}

void solve(const Group &grp,const Wire& w,const Wire& plant,const Phase& control){
    Set all;
    for(auto mask:grp.masks) all|=mask;
    assert(int(all.count())==grp.m && compatible(grp,plant,control,all));
    Phase phase{};
    bool good[15][10][10]{};
    for(int i=0;i<grp.n;i++){
        auto [u,v]=grp.pairs[i];
        int count=0;
        for(int a=0;a<10;a++) for(int b=0;b<10;b++){
            phase[u]=a;phase[v]=b;
            good[i][a][b]=compatible(grp,w,phase,grp.masks[i]);
            count+=good[i][a][b];
        }
        cout<<count<<" ";
    }
    Result joint,equal;
    int checked=0;
    int end=1;
    for(size_t i=0;i<grp.panels.size();i++) end*=10;
    for(int tup=0;tup<end;tup++){
        int rem=tup;
        bool aligned=true;
        for(int p:grp.panels){
            phase[p]=rem%10;
            rem/=10;
            if(phase[p]!=tup%10) aligned=false;
        }
        int alive=0;
        for(int i=0;i<grp.n;i++){
            auto [u,v]=grp.pairs[i];
            if(good[i][phase[u]][phase[v]]) alive|=1<<i;
        }
        Result best=subsets(grp.masks,alive,[&](Set subset){
            checked++;
            return compatible(grp,w,phase,subset);
        });
        joint.record(best.max_cells,best.max_rows);
        if(aligned) equal.record(best.max_cells,best.max_rows);
    }
    cout<<joint.max_cells<<" "<<joint.max_rows<<" "<<equal.max_cells<<" "<<equal.max_rows
        <<" "<<checked<<endl;
}

int main(){
    ios_base::sync_with_stdio(false);
    int tests=get();
    while(tests--){
        int n=get();
        vector<Set> masks;
        int alive=0;
        for(int i=0;i<n;i++) masks.emplace_back(get());
        vector<Set> bad(get());
        for(auto &s:bad) s=Set(get());
        auto ok=[&](Set s){
            for(auto b:bad) if((s&b)==b) return false;
            return true;
        };
        for(int i=0;i<n;i++) if(ok(masks[i])) alive|=1<<i;
        Result r=subsets(masks,alive,ok);
        assert(r.max_cells==get() && r.max_rows==get());
    }
    Wire w=packet();
    Group a,b;
    for(int key=0;key<24;key++){
        for(int p=0;p<10;p++) for(int t=0;t<135;t++) for(int x=0;x<N;x++){
            int y=get();
            forward_map[p][t][x]=y;
            inverse_map[p][t][y]=x;
        }
        Wire plant=packet();
        Phase control;
        for(auto &v:control) v=get();
        solve(a,w,plant,control);
        solve(b,w,plant,control);
    }
}
