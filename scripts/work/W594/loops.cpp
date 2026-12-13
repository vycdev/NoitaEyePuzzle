#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
#include <bitset>
using namespace std;
using P=array<int,82>;
struct Arc{int a,b;};
P f,g,id;
int n;
mt19937_64 rng;
struct Graph{
    Arc adj[2][82][2];
    int deg[2][82]={};
    bool used[82]={};
    vector<Arc> stack;
    vector<int> result;
    void add(int k,int a,int b){
        if(a==b) return;
        adj[k][a][deg[k][a]++]={a,b};
        adj[k][b][deg[k][b]++]={a,b};
        assert(deg[k][a]<=2 && deg[k][b]<=2);
    }
    bool sortcycle(){
        int indeg[82]={},left[82]={},next[82][2],cnt[82]={};
        for(int i=0;i<int(stack.size());i++){
            auto [u,v]=stack[i];
            indeg[v]++;
            next[u][cnt[u]++]=v;
            if(!(i%2)) left[u]=left[v]=u;
        }
        vector<int> q;
        for(auto [u,v]:stack) if(!indeg[u]){
            q.push_back(u);
            indeg[u]=-1;
        }
        result.clear();
        while(!q.empty()){
            int u=q.back();q.pop_back();
            result.push_back(left[u]);
            for(int j=0;j<cnt[u];j++){
                int v=next[u][j];
                if(!--indeg[v]) q.push_back(v);
            }
        }
        return result.size()==stack.size();
    }
    int calls=0;
    bool dfs(int s,int x,int k){
        if(++calls>500) return false;
        used[x]=true;
        for(int j=0;j<deg[k][x];j++){
            auto e=adj[k][x][j];
            int y=e.a+e.b-x;
            stack.push_back(e);
            if(y==s && k && sortcycle()) return true;
            if(!used[y] && dfs(s,y,1-k)) return true;
            stack.pop_back();
        }
        used[x]=false;
        return false;
    }
    bool make(P p){
        P h;
        for(int k=0;k<82;k++) h[p[k]]=k;
        for(int x=0;x<n;x++){
            add(0,x,f[x]);add(1,h[x],h[g[x]]);
            if(p[x]<n && p[f[x]]==g[p[x]]){
                result={x};return true;
            }
        }
        for(int x=0;x<n;x++) if(dfs(x,x,0)) return true;
        return false;
    }
};
void step(P &p,int x){
    int v=p[x];
    assert(x<n && v<n);
    int k=find(p.begin(),p.end(),g[v])-p.begin();
    swap(p[x],p[k]);swap(p[x],p[f[x]]);
}
struct Candidate{
    vector<int> line;
    bitset<83> ranks[9];
    int d[9]={};
};
int lens[]={98,102,117,101,136,123,118,119,113};
int order[]={4,5,7,6,2,8,1,3,0};
Candidate build(vector<int> r){
    Candidate c;c.line=r;
    P t=id,p=id;
    int prev=66;
    for(int pos=1;pos<=135;pos++){
        int x=r[pos-1];
        int rank=(t[x]+17*pos)%82;
        prev=rank+(rank>=prev);
        swap(t[x],t[f[x]]);
        for(int l=0;l<9;l++) if(pos<lens[l]){
            c.ranks[l][prev]=true;
            c.d[l]+=x!=p[x];
        }
        step(p,x);
    }
    return c;
}
bool assemble(vector<Candidate> &pool,int *sel){
    bitset<83> seen;seen[66]=true;
    int diff=0;
    for(int l:order){
        int best=-1;
        for(int i=0;i<int(pool.size());i++){
            int score=(seen|pool[i].ranks[l]).count()*1000+pool[i].d[l];
            if(score>best){best=score;sel[l]=i;}
        }
        diff+=pool[sel[l]].d[l];seen|=pool[sel[l]].ranks[l];
    }
    return seen.all() && diff>20;
}
int main(){
    clock_t start=clock();
    iota(id.begin(),id.end(),0);
    int i,j; unsigned long long seed;
    int mult[]={2,3,5,7,9,11,13,17};
    while(cin>>i>>j>>n>>seed){
        rng.seed(seed);
        for(int x=0;x<82;x++){
            f[x]=(mult[i/8]*x+i%8+1)%82;
            g[x]=(mult[j/8]*x+j%8+1)%82;
        }
        vector<Candidate> pool;
        bool ok=false;
        int visits=0,sel[9];
        while(visits<100000 && pool.size()<2048 && !ok){
            P p=id;
            vector<int> line;
            int begin=rng()%32;
            while(line.size()<135 && visits<100000){
                visits++;
                if(int(line.size())>=begin){
                    Graph graph;
                    if(graph.make(p)){
                        auto q=p;
                        for(int x:graph.result) step(q,x);
                        assert(q==p);
                        for(int t=0;line.size()<135;t++) line.push_back(graph.result[t%graph.result.size()]);
                        break;
                    }
                }
                vector<int> choices;
                for(int x=0;x<n;x++) if(p[x]<n) choices.push_back(x);
                if(choices.empty()) break;
                int x=choices[rng()%choices.size()];
                line.push_back(x);step(p,x);
            }
            if(line.size()==135){
                pool.push_back(build(line));
                if(pool.size()<20 || pool.size()%32==0) ok=assemble(pool,sel);
            }
        }
        cout<<i<<" "<<j<<" "<<n<<" "<<visits<<" "<<pool.size();
        if(ok) for(int l=0;l<9;l++) for(int t=0;t<lens[l]-1;t++)
            cout<<" "<<pool[sel[l]].line[t];
        cout<<"\n";
    }
    cerr<<"cpu "<<double(clock()-start)/CLOCKS_PER_SEC<<"\n";
}
