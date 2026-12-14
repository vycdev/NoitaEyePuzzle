// m=2 projection. Any unique incoming history must also explain ALL predecessors
// and successors of that y. Count a choice of one unique incoming history as one node.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <set>
#include <vector>
using namespace std;
using Mask=unsigned __int128;
Mask unit(int i){return Mask(1)<<i;}
int sizeOf(Mask n){return __builtin_popcountll(n)+__builtin_popcountll(n>>64);}
struct Pair {
    Mask options;
    int b;
};
struct Option {
    Mask needed,ban;
    int r,b;
    vector<Pair> in;
};
struct Single {
    int n,limit,cap,target;
    int inv[4][84];
    vector<int> order;
    vector<Option> cand[84];
    Mask can[84]{};
    array<int,20> depth{};
    int nodes=0,terminal=0,budget=0,conflict=0,supply=0;
    vector<Pair> pairs;

    int visit(int pos,int d,Mask ranks,Mask ban,Mask zero,Mask one) {
        if(nodes>=cap) return -1;
        ++nodes;
        if(d<20) ++depth[d];
        if((ranks&ban)||(zero&one)) {++conflict;return 0;}
        if(sizeOf(ranks)>limit){++budget;return 0;}
        // Obligatory disjunctions over ranks with a specified bit. Unit propagation.
        bool changed;
        do {
            changed=false;
            for(Pair e:pairs) {
                Mask &mine=e.b?one:zero;
                if(e.options&mine)continue;
                Mask avail=e.options&~(ban|(e.b?zero:one));
                if(!avail){++conflict;return 0;}
                if(!(avail&(avail-1))) {
                    ranks|=avail; mine|=avail; changed=true;
                }
            }
        }while(changed);
        int cost=sizeOf(ranks);
        if(cost>limit){++budget;return 0;}
        // Disjoint residual predecessor clauses cost at least one rank each.
        Mask packed=ranks;
        for(auto e:pairs) if(!(packed&e.options)) {
            packed|=e.options;
            if(++cost>limit){++budget;return 0;}
        }
        // Each y outside the unique set needs two incidences. Existing triples/quads
        // cost extra even if the remaining bank can cover every other y perfectly.
        int need=target-d;
        for(int i:order) {
            if(!(can[i]&~ban)){++supply;return 0;}
            int f=0;
            for(int j=0;j<4;++j) f+=int((ranks>>inv[j][i])&1);
            need+=max(0,f-2);
        }
        if(need<=0){++terminal;return 1;}
        // Every completion has a first next singleton in this order.
        int last=int(order.size())-need;
        for(int j=pos;j<=last;++j) {
            int y=order[j];
            for(auto &o:cand[y]) {
                if((o.ban&ranks)||(o.needed&ban))continue;
                int before=pairs.size();
                pairs.insert(pairs.end(),o.in.begin(),o.in.end());
                int ret=visit(j+1,d+1,ranks|o.needed,ban|o.ban,
                         zero|(o.b?0:unit(o.r)), one|(o.b?unit(o.r):0));
                pairs.resize(before);
                if(ret)return ret;
            }
        }
        return 0;
    }
    void run(){
        int k;cin>>k;
        for(auto &row:inv) for(int j=0;j<n;++j)cin>>row[j];
        set<int> succ[84],pred[84],seen;
        while(k--) {
            int len,last=-1;cin>>len;
            while(len--) {
                int y;cin>>y;
                seen.insert(y);
                if(last>=0){
                    succ[last].insert(y);
                    pred[y].insert(last);
                }
                last=y;
            }
        }
        order.assign(seen.begin(),seen.end());
        target=2*int(order.size())-4*limit;
        sort(order.begin(),order.end(),[&](int a,int b) {
            int u=succ[a].size()+pred[a].size(),v=succ[b].size()+pred[b].size();
            return u!=v?u>v:a<b;
        });
        for(int y:order) {
            for(int a=0;a<4;a++)can[y]|=unit(inv[a][y]);
            for(int h=0;h<4;++h)for(int b:{0,1}) {
                int r=inv[h][y];
                Option c{unit(r),0,r,b,{}};
                for(int a=0;a<4;++a)if(a!=h)c.ban|=unit(inv[a][y]);
                for(int z:succ[y]) c.needed|=unit(inv[2*(h%2)+b][z]);
                for(int x:pred[y]) c.in.push_back({unit(inv[h/2][x])|unit(inv[2+h/2][x]),h%2});
                if(!(c.needed&c.ban))cand[y].push_back(c);
            }
        }
        int result=visit(0,0,0,0,0,0);
        cout<<result<<' '<<nodes<<' '<<conflict<<' '<<budget<<' '<<supply<<' '<<target;
        for(int k:depth)cout<<' '<<k;
        cout<<'\n';
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    for(;;) {
        Single a;
        if(!(cin>>a.n>>a.limit>>a.cap))break;
        a.run();
    }
}
