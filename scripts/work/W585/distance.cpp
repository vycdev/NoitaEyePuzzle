// Two shortest path implementations. A wire edit costs one whatever its value.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
using namespace std;

using Vec = array<int,10>;
using Digits = array<int,6>;
struct Edge {
    unsigned short options[10]; // possible outgoing carries
    int free_to[10];           // unchanged observed symbol if possible
    unsigned short from[10];   // inverse adjacency for independent audit
    unsigned short saved[10];
};
Edge edges[4][135][9];
int wire[135], allowed[4][83];
constexpr int INF = 999;

void prepare(int n,int b){
    for(int t=0;t<n;t++) for(int d:{1,2,4,5,7,8}) for(int k=0;k<4;k++){
        auto &e=edges[k][t][d];
        e=Edge{};
        for(int h=0;h<10;h++){
            e.free_to[h]=-1;
            for(int p=0;p<83;p++) if(allowed[k][p]){
                int z=d*p+h+t*b,q=z/83;
                e.options[h]|=1<<q;
                if(z%83==wire[t]) e.free_to[h]=q;
            }
        }
        // Check the reverse graph by interval arithmetic on p, from target q.
        for(int q=0;q<10;q++) for(int h=0;h<10;h++){
            int low=q*83-h-t*b;
            int p=max(0,(low+d-1)/d),end=min(82,(low+82)/d);
            if(low+82<0) end=-1;
            while(p<=end && !allowed[k][p]) ++p;
            if(p<=end) e.from[q]|=1<<h;
            int v=low+wire[t];
            if(v>=0 && v<=82*d && v%d==0 && allowed[k][v/d]) e.saved[q]|=1<<h;
            assert(((e.from[q]>>h)&1)==((e.options[h]>>q)&1));
            assert(((e.saved[q]>>h)&1)==(e.free_to[h]==q));
        }
    }
}

Vec advance_cost(const Vec &a,const Edge &e){
    Vec r;
    r.fill(INF);
    for(int h=0;h<10;h++) if(a[h]<INF){
        for(int x=e.options[h];x;x&=x-1){
            int q=__builtin_ctz(x);
            r[q]=min(r[q],a[h]+(q!=e.free_to[h]));
        }
    }
    return r;
}

Vec retreat_cost(const Vec &a,const Edge &e){
    Vec r;
    r.fill(INF);
    for(int q=0;q<10;q++) if(a[q]<INF){
        for(int x=e.from[q];x;x&=x-1){
            int h=__builtin_ctz(x);
            r[h]=min(r[h],a[q]+1-((e.saved[q]>>h)&1));
        }
    }
    return r;
}

int solve(int n,int w,int bank,const Digits &order,const Vec *prefix){
    int best=INF,check=INF;
    for(int start=0;start+w<=n;start++){
        Vec a=prefix[start],cost={};
        for(int t=start;t<start+w;t++)
            a=advance_cost(a,edges[bank][t][order[t%6]]);
        int v=*min_element(a.begin(),a.end());
        best=min(best,v);
        for(int t=start+w-1;t>=start;t--)
            cost=retreat_cost(cost,edges[bank][t][order[t%6]]);
        int dual=INF;
        for(int h=0;h<10;h++) dual=min(dual,prefix[start][h]+cost[h]);
        assert(v==dual);
        check=min(check,dual);
    }
    assert(check==best);
    return best;
}

int main(){
    for(int k=0;k<3;k++) for(int p=0;p<83;p++) cin>>allowed[k][p];
    fill_n(allowed[3],83,1);
    int n,w,all;
    while(cin>>n>>w>>all){
        assert(n<=135 && w<=n);
        for(int i=0;i<n;i++) cin>>wire[i];
        for(int b:{0,1}){
            prepare(n,b);
            Digits order=all?Digits{1,2,4,5,7,8}:Digits{1,4,2,8,5,7};
            do{
                Vec prefix[136];
                prefix[0].fill(INF);
                prefix[0][0]=0;
                for(int t=0;t<n;t++){
                    const Edge &e=edges[3][t][order[t%6]];
                    prefix[t+1]=advance_cost(prefix[t],e);
                    for(int q=0;q<10;q++){
                        int best=INF;
                        for(int h=0;h<10;h++) if((e.from[q]>>h)&1)
                            best=min(best,prefix[t][h]+1-((e.saved[q]>>h)&1));
                        assert(best==prefix[t+1][q]);
                    }
                }
                for(int k=0;k<3;k++)
                    cout<<solve(n,n,k,order,prefix)<<' '<<solve(n,w,k,order,prefix)<<' ';
                cout<<'\n';
            }while(all && next_permutation(order.begin(),order.end()));
        }
    }
}
