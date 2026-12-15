#include "graphs.hpp"

void put(Mask v){cout<<' '<<U(v)<<' '<<U(v>>64);}
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    Case a;
    while(read(a)){
        Claims ca(a);
        Pairs cb(a);
        for(int m=2;m<=a.L;m++){
            auto g=ca.make(m),k=cb.make(m);
            assert(g==k);
            put(g.live);
            g.peel(m);
            Pairs::prune(k,m);
            assert(g==k);
            put(g.live);
            for(Mask f=g.live;f;f&=f-1) put(g.adj[first(f)]&g.live);
        }
        cout<<'\n';
    }
}
