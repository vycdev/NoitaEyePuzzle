// Evaluate one-way rank conflicts for Follow-up 5.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

struct Window {
    unsigned char count[83][32]={}, top[83]={}, first[83]={};
    int cost=0;
    uint64_t bits[2]={};
    Window(const string& x,int s,const string& q) {
        for(int i=0;i<int(q.size());i++) {
            int g=x[s+i]-40, c=q[i]-'A';
            assert(g>=0 && g<83 && c>=0 && c<32);
            auto v=++count[g][c];
            if(v>top[g]) {top[g]=v; first[g]=c;}
            else ++cost;
            bits[g/64] |= 1ULL<<(g%64);
        }
    }
};

int updated(int bound, const Window& a,const Window& b) {
    // Merging two cliques cannot remove an existing conflict. Add
    // loss of maximum agreement for each common rank, stopping at bound.
    int z=a.cost+b.cost;
    if(z>=bound) return bound;
    for(int h=0;h<2;h++) {
        auto shared=a.bits[h]&b.bits[h];
        while(shared) {
            int g=h*64+__builtin_ctzll(shared);
            shared&=shared-1;
            if(a.first[g]==b.first[g]) continue;
            int both=0;
            for(int t=0;t<32;t++)
                both=max(both,a.count[g][t]+b.count[g][t]);
            z+=a.top[g]+b.top[g]-both;
            if(z>=bound) return bound;
        }
    }
    return z;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    array<string,9> x;
    while(cin>>x[0]) {
        for(int p=1;p<9;p++) cin>>x[p];
        for(int i=0;i<16;i++) {
            int pairs=150, joins=150;
            vector<Window> v[2][9];
            for(int k=0;k<2;k++) {
                string q;
                cin>>q;
                int hits=0,least=150;
                for(int p=0;p<9;p++){
                    auto &ws=v[k][p];
                    ws.reserve(x[p].size()-q.size()+1);
                    for(int s=0;s+q.size()<=x[p].size();s++) {
                        ws.emplace_back(x[p],s,q);
                        int z=ws.back().cost;
                        hits += z==0;
                        least=min(z,least);
                    }
                }
                cout<<hits<<' '<<least<<' ';
            }
            for(int p=0;p<8;p++) {
                for(auto& a:v[0][p]) for(auto& b:v[1][p^1]) pairs=updated(pairs,a,b);
                joins=updated(joins,v[0][p].back(),v[1][p+1].front());
            }
            cout<<pairs<<' '<<joins<<'\n';
        }
    }
}
