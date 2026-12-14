// E: enumerate all distinct spellings twice. Forward by residual edge
// counts, backward by fixing an unlabelled last-exit tree first.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using I = int64_t;
constexpr int K=26, C=K*K*K;
struct Cost {I log; int num,den;};
Cost costs[2][C*K];
struct Int {
    unsigned v[32]={1};
    int used=1;
    void mul(int x){
        uint64_t carry=0;
        for(int i=0;i<used;++i){
            carry+=uint64_t(v[i])*x;
            v[i]=unsigned(carry);
            carry>>=32;
        }
        if(carry){assert(used<32);v[used++]=unsigned(carry);}
    }
    int cmp(const Int &b) const {
        if(used!=b.used) return used>b.used?1:-1;
        for(int i=used-1;i>=0;--i) if(v[i]!=b.v[i]) return v[i]>b.v[i]?1:-1;
        return 0;
    }
};
struct Stop{};
struct Scan {
    int n,root,start,mat[K][K]={},out[K]={},reserve[K],path[32];
    vector<int> adj[K],verts;
    Cost *table;
    I target=0;
    Int orig_num,orig_den;
    uint64_t ways=0,higher=0,tie=0,nodes=0,close=0;
    bool reverse;
    Scan(const string &x,bool rev):n(x.size()),table(costs[rev]),reverse(rev){
        fill_n(reserve,K,-1);
        for(int i=0;i<n;++i){
            int a=path[i]=x[rev?n-i-1:i]-'A';
            if(i){
                int b=path[i-1];
                if(!mat[b][a]++) adj[b].push_back(a);
                ++out[b];
            }
            if(i>=3){
                Cost q=table[index(i)];
                target+=q.log;
                orig_num.mul(q.num); orig_den.mul(q.den);
            }
        }
        root=path[n-1];start=path[0];
        for(int a=0;a<K;++a) if(out[a] && a!=root) verts.push_back(a);
        sort(verts.begin(),verts.end(),[&](int a,int b){return adj[a].size()<adj[b].size();});
    }
    inline int index(int i) const {
        return ((path[i-3]*K+path[i-2])*K+path[i-1])*K+path[i];
    }
    void end(I delta){
        ++ways;
        if(delta>2*(n-3)) ++higher;
        else if(delta>=-2*(n-3)){
            ++close;
            Int a=orig_den,b=orig_num;
            for(int i=3;i<n;++i){
                Cost q=table[index(i)];
                a.mul(q.num); b.mul(q.den);
            }
            int cmp=a.cmp(b);
            higher+=cmp>0;
            tie+=cmp==0;
        }
    }
    void walk(int pos,int u,I delta){
        if((++nodes&1048575)==0 && double(clock())/CLOCKS_PER_SEC>=749.) throw Stop{};
        if(pos==n){
            assert(u==root);
            end(delta);
            return;
        }
        if(!out[u]) return;
        --out[u];
        for(int v:adj[u]){
            if(!mat[u][v]) continue;
            if(reverse && u!=root){
                if(!out[u] && v!=reserve[u]) continue;
                if(out[u] && v==reserve[u] && mat[u][v]==1) continue;
            }
            if(v!=root && !out[v]) continue;
            path[pos]=v;
            --mat[u][v];
            walk(pos+1,v,delta+(pos>=3?table[index(pos)].log:0));
            ++mat[u][v];
        }
        ++out[u];
    }
    void trees(size_t k){
        if(k==verts.size()){
            walk(1,start,-target);
            return;
        }
        int a=verts[k];
        for(int b:adj[a]){
            int w=b;
            while(reserve[w]!=-1) w=reserve[w];
            if(w==a) continue;
            reserve[a]=b;
            trees(k+1);
            reserve[a]=-1;
        }
    }
};
int main(){
    vector<I> logs;
    int m;
    cin>>m;
    for(int j=0;j<=m;++j){I v;cin>>v;logs.push_back(v);}
    int num[C*K],den[C];
    fill_n(num,C*K,1);fill_n(den,C,26);
    string x;
    for(int i=0;i<16;++i){
        cin>>x;
        int q=0;
        for(int j=0;j<int(x.size());++j){
            q=q%C*K+(x[j]-'A');
            if(j>=3){++num[q];++den[q/K];}
        }
    }
    for(int q=0;q<C*K;++q){
        int a=num[q],b=den[q/K],r=0,v=q;
        assert(max(a,b)<=m && m<65536);
        for(int j=0;j<4;++j){r=r*K+v%K;v/=K;}
        costs[0][q]=costs[1][r]={logs[a]-logs[b],a,b};
    }
    int id;
    try{
        while(cin>>id>>x){
            assert(x.size()<=32);
            Scan f(x,false),r(x,true);
            f.walk(1,f.start,-f.target);
            r.trees(0);
            assert(f.ways==r.ways && f.higher==r.higher && f.tie==r.tie && f.tie);
            cout<<id<<" "<<f.ways<<" "<<f.higher<<" "<<f.tie<<" "<<f.close
                <<" "<<f.nodes<<" "<<r.nodes<<"\n";
        }
    }catch(const Stop &){
        cerr<<"time cap\n";
    }
    cerr<<"native CPU "<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
