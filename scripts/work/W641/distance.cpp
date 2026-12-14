// Two-sided shortest paths for a fixed pair of taps. No source reconstruction.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
using Row = vector<int>;
constexpr int M=83, INF=9999;

struct Best {
    int cost=INF, alt=INF, wire=-1;
    // At a fixed (q,r), different incoming p give different y because u != 0.
    // Backward at (p,q), each outgoing r also gives a different y.
    void offer(int d,int y) {
        if(d<cost) {alt=cost; cost=d; wire=y;}
        else if(d<alt) alt=d;
    }
    int avoiding(int y,bool strict) const {return strict && wire==y ? alt : cost;}
};
using Table = array<array<Best,M>,M>;

int forward(const Row& w,const Row& u,const Row& v,const Row& allowed,bool X,bool strict) {
    Table a,b;
    Table *src=&a,*dst=&b;
    a[66][66]={0,INF,66};
    for(int t=0;t<(int)w.size();++t) {
        for(auto& line:*dst) line.fill(Best{});
        for(int p=0;p<M;++p) for(int q=0;q<M;++q) {
            Best here=(*src)[p][q];
            if(here.cost==INF) continue;
            int shift=(p*u[t]+q*v[t])%M;
            for(int x:allowed) {
                int y=(x+shift)%M;
                if(X) {
                    int d=here.avoiding(y,strict);
                    if(d!=INF) (*dst)[q][x].offer(d+(y!=w[t]),y);
                } else if(!strict || y!=q) {
                    int &d=(*dst)[q][y].cost;
                    d=min(d,here.cost+(y!=w[t]));
                }
            }
        }
        swap(src,dst);
    }
    int best=INF;
    for(auto& line:*src) for(auto& e:line) best=min(best,e.cost);
    return best;
}

// Work backwards over possible emitted ranks and infer source by subtraction.
int backward(const Row& w,const Row& u,const Row& v,const Row& allowed,bool X,bool strict) {
    bool ok[M]={};
    for(int x:allowed) ok[x]=true;
    Table a,b;
    Table *later=&a,*earlier=&b;
    for(auto& row:a) for(auto& e:row) e.cost=0;
    for(int t=(int)w.size()-1;t>=0;--t) {
        // Only start states reachable in principle at this clock.
        Row domain=allowed;
        if(!X) {
            domain.clear();
            for(int i=0;i<M;i++) domain.push_back(i);
        }
        for(int q:(t==0?Row{66}:domain)) {
            int floor=INF;
            for(int r:domain) floor=min(floor,(*later)[q][r].cost);
            for(int p:(t<2?Row{66}:domain)) {
                int low=INF,next=INF,first=-1;
                int off=(M*M-u[t]*p-v[t]*q)%M;
                for(int z=0;z<M;++z) {
                    int y=(z+w[t])%M;
                    if(!X && strict && y==q) continue;
                    int x=(y+off)%M;
                    if(!ok[x]) continue;
                    auto &future=(*later)[q][X?x:y];
                    int c=(X && strict && future.wire==y ? future.alt : future.cost);
                    if(c==INF) continue;
                    c+=(z!=0);
                    if(c<low) {next=low; low=c; first=y;}
                    else next=min(next,c);
                    // All remaining choices now have cost >= floor+1.
                    if((X && strict ? next : low)<=floor+1) break;
                }
                (*earlier)[p][q]={low,next,first};
            }
        }
        swap(later,earlier);
    }
    auto &e=(*later)[66][66];
    return strict && X && e.wire==66?e.alt:e.cost;
}

int main() {
    int n,m,xmode,strict;
    while(cin>>n>>m>>xmode>>strict) {
        Row y(n),u(n),v(n),allowed(m);
        for(auto* row:{&y,&u,&v,&allowed}) for(auto& z:*row) cin>>z;
        assert(cin && *min_element(u.begin(),u.end())>0);
        int a=forward(y,u,v,allowed,xmode,strict);
        int b=backward(y,u,v,allowed,xmode,strict);
        assert(a==b);
        cout<<a<<'\n';
    }
}
