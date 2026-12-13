// Anonymous necessary conditions on consecutive triples. See runlag.py.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <numeric>
using namespace std;
constexpr int N=83;
struct Triple {int p,r,s;};
using Labels=array<int,N>;
using Grid=array<int,N*N>;
struct Sets {
    Labels parent;
    Sets() {iota(parent.begin(),parent.end(),0);}
    int find(int x) {return parent[x]==x?x:parent[x]=find(parent[x]);}
    bool join(int x,int y) {
        x=find(x); y=find(y);
        if(x==y) return false;
        parent[max(x,y)]=min(x,y);
        return true;
    }
};
Labels forward(const vector<Triple>& t,int mode) {
    Sets uf;
    Grid seen;
    bool changed;
    do {
        seen.fill(-1);
        changed=false;
        for(auto [p,r,s]:t) {
            int &v=seen[p*N+(mode?uf.find(r):r)];
            if(v<0) v=s;
            else changed|=uf.join(s,v);
        }
        if(mode==2) {
            seen.fill(-1);
            for(auto [p,r,s]:t) {
                int &v=seen[p*N+uf.find(s)];
                if(v<0) v=r;
                else changed|=uf.join(r,v);
            }
        }
    } while(changed && mode);
    for(int i=0;i<N;i++) uf.find(i);
    return uf.parent;
}
// Alternative: precompute all pairs sharing the same left context.
// Recolor entire classes on each merge. Traverse comparisons backwards.
struct Imp {int p,r,s,u,v;};
Labels replay(const vector<Imp>& pairs,const Labels& ban,int mode) {
    Labels col;
    iota(col.begin(),col.end(),0);
    array<unsigned __int128,N> groups;
    for(int i=0;i<N;i++) groups[i]=((unsigned __int128)1)<<i;
    bool changed;
    auto merge=[&](int a,int b) {
        int x=min(col[a],col[b]),y=max(col[a],col[b]);
        if(x==y) return;
        changed=true;
        groups[x]|=groups[y];
        for(auto mask=groups[y];mask;mask&=mask-1) {
            unsigned long long lo=mask;
            int k=lo?__builtin_ctzll(lo):64+__builtin_ctzll(mask>>64);
            col[k]=x;
        }
    };
    do {
        changed=false;
        for(auto [p,r,s,u,v]:pairs) {
            if(ban[p]|ban[r]|ban[s]|ban[u]|ban[v]) continue;
            if(r==u || (mode && col[r]==col[u])) merge(s,v);
            if(mode==2 && col[s]==col[v]) merge(r,u);
        }
    } while(mode && changed);
    return col;
}
int main() {
    int m,a,b,c,mode;
    while(cin>>m>>a>>b>>c>>mode) {
        vector<Triple> all(m);
        for(auto &t:all) cin>>t.p>>t.r>>t.s;
        vector<Imp> pairs;
        for(int i=m-1;i>=0;i--) {
            auto [p,r,s]=all[i];
            for(int j=0;j<i;j++) if(p==all[j].p)
                pairs.push_back({p,r,s,all[j].r,all[j].s});
        }
        auto check=[&](int x,int y,int z,int rule) {
            Labels ban{};
            ban[x]=ban[y]=ban[z]=1;
            vector<Triple> t;
            for(auto v:all) if(!ban[v.p]&&!ban[v.r]&&!ban[v.s]) t.push_back(v);
            Labels lab=forward(t,rule);
            assert(lab==replay(pairs,ban,rule));
            Labels counts{};
            for(int i=0;i<N;i++) if(!ban[i]) counts[lab[i]]++;
            return *max_element(counts.begin(),counts.end());
        };
        if(mode>=0) cout<<check(a,b,c,mode)<<'\n';
        else {
            for(int rule=0;rule<3;rule++) {
                array<int,N+1> hist{};
                for(int x=0;x<N;x++) for(int y=x+1;y<N;y++) for(int z=y+1;z<N;z++)
                    hist[check(x,y,z,rule)]++;
                for(int v:hist) cout<<v<<" ";
                cout<<endl;
            }
        }
    }
}
