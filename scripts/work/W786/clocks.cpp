// Anonymous decision with arbitrary common ternary clock permutations.
// A: close tag/feature equalities, branch on tag classes, then color the feature graph.
// B: domains of T, H and explicit clock permutations. No equality merging.
#ifdef NDEBUG
#error These proofs require assertions
#endif
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <numeric>
#include <set>
#include <tuple>
#include <vector>
using namespace std;

constexpr int K=27, R=81, F=729, L=140, V=R+F+L;
using Triple=array<int,3>;
struct Row { int t,r,z; };
struct Capped {};
int n, k, j, late, d, panels;
int group[R+1];
vector<int> ys[9];
long long nodes;
double deadline;
double cpu(){ return double(clock())/CLOCKS_PER_SEC; }
void visit(){
    if ((++nodes & 255)==1 && cpu()>=deadline) throw Capped{};
}
int tag[R], feature[F];
int bits(int m){return __builtin_popcount(m);}
int low(int m){assert(m);return __builtin_ctz(m);}
int replace_spare(int r){return r==n?d:r;}

namespace Imply {
vector<Row> edges;
#ifdef PROOF_ONLY
vector<int> tree;
#endif
int parent[R+F], weight[R+F], neighbor[R+F][L], mask[R+F], anchor[3];
int root(int u){
    while(parent[u]!=u) u=parent[u];
    return u;
}
// Roll back individual integer writes when returning from a trial color.
struct Change {int *var, old;};
vector<Change> logbook;
void put(int &v,int w){logbook.push_back({&v,v}); v=w;}
void undo(size_t s){
    while(logbook.size()>s){
        auto c=logbook.back();logbook.pop_back();*c.var=c.old;
    }
}
vector<pair<int,int>> work;
bool merge(int x,int y){
    work.clear();work.emplace_back(x,y);
    while(!work.empty()){
        auto [a,b]=work.back();work.pop_back();
        a=root(a);b=root(b);
        if(a==b) continue;
        if(mask[a]&mask[b]) return false;
        if(weight[a]<weight[b]) swap(a,b);
        put(parent[b],a); put(weight[a],weight[a]+weight[b]); put(mask[a],mask[a]|mask[b]);
        for(int t=late+j+1;t<L;t++){
            int u=neighbor[b][t];
            if(u<0) continue;
            int &v=neighbor[a][t];
            if(v<0) put(v,u);
            else work.emplace_back(u,v);
        }
    }
    return true;
}
vector<int> graph[F];
int color[F];
bool paint(int used){
    visit();
    int best=-1,score=-1,allowed=0;
    for(int u=0;u<k*k;u++) if(color[u]<0 && !graph[u].empty()){
        int free=7;
        for(int v:graph[u]) if(color[v]>=0) free &= ~(1<<color[v]);
        if(!free)return false;
        int s=10000*(3-bits(free))+int(graph[u].size());
        if(s>score) best=u,score=s,allowed=free;
    }
    if(best<0)return true;
    for(int c=0;c<=min(2,used);c++) if(allowed>>c & 1){
        color[best]=c;
        if(paint(max(used,c+1)))return true;
        color[best]=-1;
    }
    return false;
}
bool finish(){
    for(int i=0;i<k*k;i++)graph[i].clear(),color[i]=-1;
    vector<int> at[L];
    for(auto e:edges){
        int u=root(R+e.z)-R;
        for(int v:at[e.t]) if(u!=v){
            graph[u].push_back(v);
            graph[v].push_back(u);
        }
        at[e.t].push_back(u);
    }
    if(!paint(0))return false;
    for(int r=0;r<n;r++){
        tag[r]=-1;
        for(int c=0;c<3;c++) if(root(r)==root(anchor[c]))tag[r]=c;
        assert(tag[r]>=0);
    }
    for(int z=0;z<k*k;z++)feature[z]=max(0,color[root(R+z)-R]);
    return true;
}
bool search(){
    visit();
    int best=-1, choices=0, score=-1;
    int a[3]={root(anchor[0]),root(anchor[1]),root(anchor[2])};
    for(int u=0;u<n;u++) if(parent[u]==u && u!=a[0] && u!=a[1] && u!=a[2]){
        int dom=0;
        for(int c=0;c<3;c++) if(!(mask[u]&mask[a[c]])) dom|=1<<c;
        if(!dom){
#ifdef PROOF_ONLY
            tree.push_back(u);
#endif
            return false;
        }
        int v=(3-bits(dom))*10000 + weight[u];
        if(v>score)score=v,best=u,choices=dom;
    }
#ifdef PROOF_ONLY
    if(best<0)return true;
    tree.push_back(best);
#else
    if(best<0)return finish();
#endif
    for(int c=0;c<3;c++) if(choices>>c&1){
        size_t pin=logbook.size();
        if(merge(best,a[c])){
            if(search())return true;
        }
#ifdef PROOF_ONLY
        else tree.push_back(-1);
#endif
        undo(pin);
    }
    return false;
}
bool solve(){
    edges.clear();logbook.clear();
    int freq[K]={};
    for(int p=0;p<panels;p++){
        auto &y=ys[p];
        for(int t=late+j+1;t<int(y.size());t++){
            int r=replace_spare(y[t]),b=replace_spare(y[t-j]),c=replace_spare(y[t-j-1]);
            if(min({r,b,c})<0)continue;
            edges.push_back({t,r,group[b]*k+group[c]});
            freq[group[r]]++;
        }
    }
#ifdef PROOF_ONLY
    // A feature seen only once cannot constrain any tag. Drop it before
    // computing branching weights. The verifier retains the original events.
    int times[F]={};
    for(auto e:edges)times[e.z]++;
    edges.erase(remove_if(edges.begin(),edges.end(),[&](Row e){return times[e.z]==1;}),edges.end());
    fill(freq,freq+K,0);
    for(auto e:edges)freq[group[e.r]]++;
#endif
    for(int u=0;u<R+k*k;u++){
        parent[u]=u;weight[u]=1;mask[u]=u<n?1<<group[u]:0;
        fill(neighbor[u],neighbor[u]+L,-1);
    }
    vector<pair<int,int>> initial;
    for(auto e:edges){
        int a=e.r,b=R+e.z;
        for(int i=0;i<2;i++,swap(a,b)){
            weight[a]++;
            int &entry=neighbor[a][e.t];
            if(entry<0)entry=b;
            else initial.emplace_back(entry,b);
        }
    }
    for(auto [a,b]:initial)if(!merge(a,b)){
#ifdef PROOF_ONLY
        tree.push_back(-1);
#endif
        return false;
    }
    int choice=0,score=-1;
    for(int x=0;x<k;x++){
        int s=freq[x];
        for(int r=0;r<n;r++)if(group[r]==x)s+=weight[root(r)];
        if(s>score)choice=x,score=s;
    }
    int z=0;
    for(int r=0;r<n;r++)if(group[r]==choice)anchor[z++]=r;
    assert(z==3);
    return search();
}
}

#ifndef PROOF_ONLY
namespace Explicit {
using Domains=array<unsigned char,V>;
struct Constraint {int x,y,z;bool triple;};
vector<Constraint> rel;
vector<int> linked[V];
Triple sigma[6]={{0,1,2},{0,2,1},{1,0,2},{1,2,0},{2,0,1},{2,1,0}};
struct Support { unsigned char a,b,c; };
Support table[2][8][8][64];
void init(){
    for(int tri=0;tri<2;tri++)for(int x=1;x<8;x++)for(int y=1;y<8;y++)
    for(int z=1;z<(tri?8:64);z++){
        auto &s=table[tri][x][y][z];
        for(int p=0;p<6;p++) for(int h=0;h<(tri?1:3);h++){
            int a=1<<(tri?sigma[p][0]:sigma[p][h]);
            int b=1<<(tri?sigma[p][1]:h);
            int c=1<<(tri?sigma[p][2]:p);
            if((x&a)&&(y&b)&&(z&c))s.a|=a,s.b|=b,s.c|=c;
        }
    }
}
void add(int a,int b,int c,bool triple){
    for(int i:{a,b,c})linked[i].push_back(int(rel.size()));
    rel.push_back({a,b,c,triple});
}
bool dfs(Domains dom,int trigger){
    visit();
    vector<int> pending;
    if(trigger<0){
        pending.resize(rel.size());
        iota(pending.begin(),pending.end(),0);
    }else pending=linked[trigger];
    while(!pending.empty()){
        int q=pending.back();pending.pop_back();
        auto [a,b,c,t]=rel[q];
        auto s=table[t][dom[a]][dom[b]][dom[c]];
        if(!s.a)return false;
        auto shrink=[&](int i,unsigned char v){
            if(dom[i]!=v){
                dom[i]=v;
                for(int pos:linked[i])if(pos!=q)pending.push_back(pos);
            }
        };
        shrink(a,s.a);shrink(b,s.b);shrink(c,s.c);
    }
    // Decide every tag and every actually constrained feature.
    int best=-1,score=0;
    for(int i=0;i<R+k*k;i++){
        int count=bits(dom[i]);
        if(count<2 || linked[i].empty())continue;
        int s=int(linked[i].size())*(count==2?5:3);
        if(s>score)score=s,best=i;
    }
    if(best<0){
        for(int i=0;i<n;i++)tag[i]=low(dom[i]);
        for(int i=0;i<k*k;i++)feature[i]=low(dom[R+i]);
        return true;
    }
    for(int choices=dom[best];choices;choices&=choices-1){
        dom[best]=choices&-choices;
        if(dfs(dom,best))return true;
    }
    return false;
}
bool solve(){
    for(auto &v:linked)v.clear();
    rel.clear();
    vector<int> pools[K];
    for(int r=0;r<n;r++)pools[group[r]].push_back(r);
    for(int i=0;i<k;i++)add(pools[i][0],pools[i][1],pools[i][2],true);
    set<tuple<int,int,int>> ev;
    int count[F]={};
    for(int t=0;t<L;t++) for(int p=0;p<panels;p++){
        const auto &row=ys[p];
        if(t<=late+j || t>=int(row.size()))continue;
        int r=row[t],x=row[t-j-1],y=row[t-j];
        if(d<0 && (r==n||x==n||y==n))continue;
        int z=k*group[x==n?d:x]+group[y==n?d:y];
        if(ev.emplace(t,r==n?d:r,z).second)count[z]++;
    }
    for(auto [t,r,z]:ev)if(count[z]>1)add(r,R+z,R+F+t,false);
    Domains dom;
    dom.fill(7);
    fill(dom.begin()+R+F,dom.end(),63);
    int h=0,most=-1;
    for(int x=0;x<k;x++){
        int s=0;for(int u:pools[x])s+=int(linked[u].size());
        if(s>most)h=x,most=s;
    }
    for(int u=0;u<3;u++)dom[pools[h][u]]=1<<u;
    int a=R+F;
    for(int t=R+F;t<V;t++) if(linked[t].size()>linked[a].size())a=t;
    dom[a]=1;
    if(!dfs(dom,-1))return false;
    for(auto [t,r,z]:ev)if(count[z]==1){
        // Filled in replay once the clock permutation is completed.
        feature[z]=-1;
    }
    return true;
}
}

// Check that a partial mapping at every clock extends to a permutation.
// Fill singleton H values in the explicit route, where they were elided.
void replay(bool alternate){
    int seen[L][3], back[L][3];
    for(int t=0;t<L;t++)for(int i=0;i<3;i++)seen[t][i]=back[t][i]=-1;
    for(int a=0;a<n;a++)for(int b=0;b<a;b++)if(group[a]==group[b])assert(tag[a]!=tag[b]);
    for(int pass=0;pass<2;pass++)for(int p=0;p<panels;p++){
        auto &row=ys[p];
        for(int t=late+j+1;t<int(row.size());t++){
            int a=replace_spare(row[t]), b=replace_spare(row[t-j]), c=replace_spare(row[t-j-1]);
            if(min({a,b,c})<0)continue;
            int &h=feature[alternate?group[c]*k+group[b]:group[b]*k+group[c]];
            int u=tag[a];
            if(h<0){
                if(!pass)continue;
                h=back[t][u];
                if(h<0)for(int v=0;v<3;v++)if(seen[t][v]<0){h=v;break;}
            }
            assert(h>=0 && h<3 && u>=0 && u<3);
            assert(seen[t][h]<0 || seen[t][h]==u);
            assert(back[t][u]<0 || back[t][u]==h);
            seen[t][h]=u;back[t][u]=h;
        }
    }
}

int main(){
    Explicit::init();
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    double spent[2]={},budget;
    cin>>budget;
    int forced;
    while(cin>>n>>j>>late>>panels>>forced){
        assert(n<=R && panels<=9);
        k=n/3;
        for(int i=0;i<n;i++)cin>>group[i];
        for(int i=0;i<panels;i++){
            int size;cin>>size;assert(size<=L);
            ys[i].resize(size);
            for(auto &x:ys[i])cin>>x;
        }
        int status=-2;
        long long calls[2]={};
        int trials=0;
        for(d=forced;d<n;d++){
            int a[2];
            trials++;
            for(int i=0;i<2;i++){
                double start=cpu();
                deadline=start+min(2.0,budget-spent[i]);
                nodes=0;
                try{
                    if(deadline<=start)throw Capped{};
                    a[i]=i?Explicit::solve():Imply::solve();
                    if(a[i])replay(i);
                }catch(Capped&){a[i]=-1;}
                spent[i]+=cpu()-start;
                calls[i]+=nodes;
            }
            if(a[0]<0 || a[1]<0){status=-1;break;}
            assert(a[0]==a[1]);
            status=a[0];
            if(forced>=0 || (d<0 && !status) || (d>=0 && status))break;
        }
        cout<<status<<' '<<trials<<' '<<calls[0]<<' '<<calls[1]<<' '<<spent[0]<<' '<<spent[1]<<endl;
    }
}

#endif
