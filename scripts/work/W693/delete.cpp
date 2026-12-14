// Verify a collection of top-independent rank-set obligations in two ways.
// Input is two independently derived lists of masks without initial slots.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using M=__uint128_t;
using List=vector<M>;
using Groups=vector<List>;
constexpr int TESTS=100000000, SPACE=2000000;
enum Verdict { POSSIBLE=0, IMPOSSIBLE=1, INCOMPLETE=2 };
struct Audit {
    int work=0,depth=0,peak=0;
};
int size82(M x){
    return __builtin_popcountll(uint64_t(x>>64))+__builtin_popcountll(uint64_t(x));
}
int descend(const Groups& f,int target,int level,M m,Audit& audit){
    if(level==int(f.size()))return POSSIBLE;
    audit.depth=max(audit.depth,level+1);
    for(M x:f[level]){
        if(audit.work==TESTS)return INCOMPLETE;
        ++audit.work;
        M next=m|x;
        if(size82(next)<=target){
            int v=descend(f,target,level+1,next,audit);
            if(v!=IMPOSSIBLE)return v;
        }
    }
    return IMPOSSIBLE;
}
// Retain duplicates, and use both breadth layers in the storage limit.
int meet(const Groups& f,int target,Audit& audit){
    List layer{(M(1)<<83)-2}, next;
    for(const List& complements:f){
        ++audit.depth;
        next.clear();
        for(M missing:complements){
            int count=min(int(layer.size()),TESTS-audit.work);
            for(int j=0;j<count;++j){
                M unused=missing & layer[j];
                if(size82(unused)>=82-target) {
                    if(layer.size()+next.size()==SPACE) {
                        audit.work+=j+1;
                        return INCOMPLETE;
                    }
                    next.push_back(unused);
                }
            }
            audit.work+=count;
            audit.peak=max(audit.peak,int(layer.size()+next.size()));
            if(count<int(layer.size()))return INCOMPLETE;
        }
        if(next.empty())return IMPOSSIBLE;
        swap(layer,next);
    }
    return POSSIBLE;
}
int main(){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n,target;
    while(cin>>n>>target){
        Groups a(n),b(n);
        for(int i=0;i<n;++i)for(auto p:{&a[i],&b[i]}){
            int len;
            cin>>len;
            while(len--){
                uint64_t lo,hi;
                cin>>lo>>hi;
                assert(cin);
                p->push_back((M(hi)<<64)+lo);
            }
        }
        Audit x,y;
        int vx=descend(a,target,0,0,x),vy=meet(b,target,y);
        if(vx==IMPOSSIBLE && vy==IMPOSSIBLE)
            assert(x.work==y.work && x.depth==y.depth);
        assert(vx==vy || vx==INCOMPLETE || vy==INCOMPLETE);
        cout<<vx<<" "<<x.work<<" "<<x.depth<<" "<<vy<<" "<<y.work<<" "
            <<y.depth<<" "<<y.peak<<endl;
    }
}
