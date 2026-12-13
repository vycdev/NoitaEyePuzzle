// Exhaustive NAE search. Trail values are (rank, colour) assignments.
// Each incident clause is revisited when an assignment becomes active.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <string>
using namespace std;
struct Search {
    int n, cap, lim;
    using Edge=vector<int>;
    vector<Edge> edges;
    vector<int> occ[90];
    long long nodes=0;
    int x[90], cnt[2]={}, trail[90], top=0;
    void add(Edge e) {
        sort(e.begin(),e.end());
        e.erase(unique(e.begin(),e.end()),e.end());
        for(int v:e) occ[v].push_back(edges.size());
        edges.push_back(e);
    }
    bool put(int v,int c) {
        if(x[v]>=0) return x[v]==c;
        if(cnt[c]==cap) return false;
        x[v]=c; ++cnt[c]; trail[top++]=v; return true;
    }
    bool dfs(int head) {
        if(lim && ++nodes>lim) return false;
        if(!lim) ++nodes;
        while(head<top) {
            int v=trail[head++];
            for(int i:occ[v]) {
                int last=-1, k=0;
                for(int w:edges[i]) {
                    if(x[w]<0){ last=w; if(++k==2) break; }
                    else if(x[w]!=x[v]) { k=2; break; }
                }
                if(!k || (k==1 && !put(last,1-x[v]))) return false;
            }
        }
        if(top==n) return true;
        int score[90]={};
        for(auto &e:edges) {
            int mask=0,k=0;
            for(int v:e) if(x[v]<0) ++k; else mask|=1<<x[v];
            if(mask==3) continue;
            for(int v:e) if(x[v]<0) score[v]+=1<<max(0,12-k*3);
        }
        int v=-1;
        for(int w=0;w<n;++w) if(x[w]<0 && (v<0 || score[w]>score[v])) v=w;
        int old=top;
        for(int c:{int(cnt[0]>cnt[1]),int(cnt[0]<=cnt[1])}) {
            if(put(v,c) && dfs(old)) return true;
            while(top>old){int w=trail[--top]; --cnt[x[w]]; x[w]=-1;}
            if(lim && nodes>lim) break;
            if(!old) break; // complement symmetry
        }
        return false;
    }
    void run() {
        fill(x,x+n,-1);
        bool sat=dfs(0);
        cout<<nodes<<" ";
        if(sat) for(int i=0;i<n;++i) cout<<x[i];
        else cout<<(lim && nodes>lim?"?":"-");
        cout<<endl;
    }
};
int main(){
    int n,cap,m,lim;
    while(cin>>n>>cap>>m>>lim) {
        Search s; s.n=n;s.cap=cap;s.lim=lim;
        for(int i=0;i<m;i++) {
            int k;cin>>k;vector<int> e(k);
            for(auto &v:e) cin>>v;
            s.add(e);
        }
        s.run();
    }
}
