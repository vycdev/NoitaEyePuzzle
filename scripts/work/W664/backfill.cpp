// Independent replay of lattice.cpp. Work backwards in the product of
// the two source chains. For an equality group keep its whole set of
// possible occurrence positions until the final expansion.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
#include <string>
using namespace std;
struct Panel {
    int m,a,b,n;
    string s;
    vector<int> at[83];
    int prev[83][162]{};
    void init() {
        for(int i=1;i<=m;++i) {
            int r;cin>>r;
            at[r].push_back(i);
            prev[r][i+1]=i;
        }
        for(auto &row:prev) for(int j=2;j<=m+1;++j)
            row[j]=max(row[j],row[j-1]);
    }
};

struct Solver {
    struct Step {int id,target,x,y;};
    const Panel &p;
    vector<Step> steps;
    vector<vector<int>> eq;
    int restrictTo[31],fixed[31]{},left[83],first[2],id[32][32][2]{},nodes=2;
    unsigned f;
    int64_t tests=0,passed=0;
    explicit Solver(const Panel &panel):p(panel){}
    bool flag(int h) const {return (f>>h)&1;}
    bool follows(int u,int v) const {
        return v<0 || flag(v)==(p.s[u]==p.s[v] && !flag(u));
    }
    void build() {
        // State is indexed by first event of the suffix, not the
        // predecessor in the prefix. 1 = empty suffix, 0 = disallowed.
        for(int i=p.a;i>=0;--i) for(int j=p.b;j>=0;--j) {
            for(int l=1;l>=0;--l) {
                if(l?j==p.b:i==p.a) continue;
                int u=l?p.a+j:i;
                int a=i+1-l,b=j+l;
                int x=a<p.a && follows(u,a)?id[a][b][0]:0;
                int y=b<p.b && follows(u,p.a+b)?id[a][b][1]:0;
                if(a+b==p.n) x=1;
                if(!(x||y)) continue;
                id[i][j][l]=nodes++;
                steps.push_back({u,id[i][j][l],x,y});
            }
        }
        first[0]=!flag(0)?id[0][0][0]:0;
        first[1]=!flag(p.a)?id[0][0][1]:0;
        assert(nodes<640);
        bool needed[640]{};
        needed[first[0]]=needed[first[1]]=true;
        for(auto it=steps.rbegin();it!=steps.rend();++it) if(needed[it->target])
            needed[it->x]=needed[it->y]=true;
        steps.erase(remove_if(steps.begin(),steps.end(),[&](Step e){return !needed[e.target];}),steps.end());
    }
    bool fits() {
        // The latest available suffix start leaves maximal room for
        // every possible earlier event. Walk until the beginning.
        ++tests;
        int d[640];d[0]=0;d[1]=p.m+1;
        for(const auto &e:steps) {
            int k=e.id,z=max(d[e.x],d[e.y]);
            if(!z) d[e.target]=0;
            else if(fixed[k]) d[e.target]=fixed[k]<z?fixed[k]:0;
            else if(restrictTo[k]>=0) d[e.target]=p.prev[restrictTo[k]][z];
            else d[e.target]=z-1;
        }
        return max(d[first[0]],d[first[1]])>0;
    }
    void expand(int j) {
        while(j>=0 && restrictTo[j]<0) --j;
        if(j<0) {
            ++passed;
            cout<<"A "<<f;
            for(int i=0;i<p.n;++i) cout<<' '<<fixed[i];
            cout<<'\n';
            return;
        }
        for(int z:p.at[restrictTo[j]]) {
            fixed[j]=z;
            if(fits()) expand(j-1);
        }
        fixed[j]=0;
    }
    void join(size_t k) {
        if(k==eq.size()) {expand(p.n-1);return;}
        const vector<int> &group=eq[k];
        int n=group.size();
        for(int h=0;h<83;++h) if(left[h]>=n) {
            left[h]-=n;
            for(int i:group) restrictTo[i]=h;
            if(fits()) join(k+1);
            left[h]+=n;
        }
        for(int i:group) restrictTo[i]=-1;
    }
    void solve(unsigned mask) {
        f=mask;
        for(int k=p.n-1;k>=0;--k) {
            vector<int> group;
            for(int i=0;i<p.n;++i) if(p.s[i]==p.s[k] && flag(i)==flag(k)) group.push_back(i);
            if(group.size()>1 && group.back()==k) eq.push_back(group);
        }
        stable_sort(eq.begin(),eq.end(),[](auto &x,auto &y){return x.size()>y.size();});
        for(int h=0;h<83;++h) left[h]=p.at[h].size();
        fill(restrictTo,restrictTo+31,-1);
        build();
        assert(fits());
        join(0);
        cout<<"T "<<mask<<' '<<tests<<' '<<passed<<'\n';
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    string x,y;int m,k;
    while(cin>>x>>y>>m>>k) {
        Panel p;
        p.a=x.size();p.b=y.size();p.m=m;p.s=x+y;p.n=p.a+p.b;
        p.init();
        while(k--) {
            unsigned f;cin>>f;
            Solver(p).solve(f);
        }
    }
}
