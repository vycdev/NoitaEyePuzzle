// Exact minima of unions of independent translates, at most five sets.
// Independent verification via forbidden common holes with reversed order.
#include <iostream>
#include <vector>
#include <bitset>
#include <array>
#include <algorithm>
using namespace std;
using B=unsigned __int128;
using F=bitset<83>;
int countb(B x) {
    return __builtin_popcountll(x)+__builtin_popcountll(x>>64);
}
struct Check {
    int n,limit=84;
    array<array<B,83>,5> trans{};
    array<array<F,83>,5> comp{};
    void visit(int i,B u) {
        if(i==n) {limit=min(limit,countb(u));return;}
        for(auto v:trans[i]) {
            B w=u|v;
            if(countb(w)<limit) visit(i+1,w);
        }
    }
    bool extra(int i,F h) const {
        if(int(h.count())<=83-limit) return false;
        if(i==n) return true;
        for(auto v:comp[i]) if(extra(i+1,h&v)) return true;
        return false;
    }
    int solve() {
        for(int i=0;i<n;i++) {
            string s;
            cin>>s;
            if(s.size()!=83) throw 1;
            for(int j=0;j<83;j++) {
                if(s[j]=='1') trans[i][0]|=B(1)<<j;
                else comp[n-1-i][0].set(j);
            }
        }
        for(int i=0;i<n;i++) for(int d=1;d<83;d++) {
            B v=trans[i][d-1];
            trans[i][d]=((v<<1)&((B(1)<<83)-1))|(v>>82);
            auto const &h=comp[i][0];
            comp[i][d]=(h>>d)|(h<<(83-d));
        }
        visit(1,trans[0][0]);
        if(extra(1,comp[0][0])) throw 2;
        return limit;
    }
};
int main(){
    int n;
    while(cin>>n) {
        Check obj;
        obj.n=n;
        cout<<obj.solve()<<'\n';
    }
}
