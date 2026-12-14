// Follow-up 5. Physically apply all setup exchanges again at every letter.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>

using namespace std;
using Deck=array<int,83>;
using Swap=pair<int,int>;
int main(){
    long long played=0;
    for(int k,seed,stride,flip,inv,dk,frame,n;cin>>k>>seed>>stride>>flip>>inv>>dk>>frame>>n;){
        assert(inv && n>frame);
        vector<int> wire(n),letters(n-frame);
        for(auto& c:wire) cin>>c;
        for(auto& r:letters) cin>>r;
        assert(cin.good());
        vector<Swap> path;
        auto round=[&](int size){
            vector<Swap> s;
            for(int i=82;i>82-size;i--){
                seed=(16807LL*seed)%2147483647;
                int j=(2LL*seed*i+2147483647)/4294967294LL;
                s.emplace_back(i,j);
            }
            return s;
        };
        bool seen[83]={true};
        int at=0;
        vector<int> lengths;
        for(int i=0;i<k;i++){
            auto s=round(stride);
            if(flip) reverse(s.begin(),s.end());
            for(auto [u,v]:s){
                path.emplace_back(u,v);
                if(u==at) at=v;
                else if(v==at) at=u;
            }
            if(!seen[at]){
                lengths.push_back(path.size());
                seen[at]=true;
            }
        }
        assert(seed==234899046 && lengths.size()==82 && lengths.back()==int(path.size()));
        Deck d;
        for(int i=0;i<83;i++) d[i]=i;
        for(auto [u,v]:round(dk?82:9)) swap(d[u],d[v]);
        int panel;
        cin>>panel;
        assert(wire[0]==d[74+panel]);
        if(frame==3) assert(wire[1]==66 && wire[2]==5);
        for(int i=frame;i<n;i++){
            int length=lengths.at(letters[i-frame]);
            for(int z=length;z>0;){
                auto [u,v]=path[--z];
                swap(d[u],d[v]);
            }
            assert(d[0]==wire[i]);
            played+=length;
        }
    }
    cout<<played<<'\n';
}
