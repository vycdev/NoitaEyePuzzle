#include "tapes.hpp"
int main() {
    ios::sync_with_stdio(false);
    while(true) {
        Prefix s;
        long cap;
        if(!(cin>>s.n>>s.m>>s.prev>>cap)) break;
        s.panels.resize(s.m);
        for(auto& row:s.panels) {
            int k;cin>>k;
            row.resize(k);
            for(int& x:row) cin>>x;
        }
        s.out.high=s.n;
        s.out.limit=cap;
        vector<Group> hit;
        s.out.accept=[&](Group g){
            hit.push_back(g);
            if(hit.size()>200000) s.out.limited=true;
        };
        s.walk(s.n,0);
        s.out.show(s.n);
        for(Group g:hit) cout<<decimal(g)<<" ";
        cout<<endl;
    }
}
