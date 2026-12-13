// Translation-invariant union bounds for six observed shift sets.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <utility>
using namespace std;
using Mask=unsigned __int128;
using Group=array<Mask,83>;
int size83(Mask x){
    return __builtin_popcountll((unsigned long long)x)+__builtin_popcountll((unsigned long long)(x>>64));
}
Mask rot(Mask m,int k){
    return ((m<<k)|(m>>(83-k)))&((Mask(1)<<83)-1);
}

struct Bound{
    array<Group,6> choices;
    long long nodes=0;
    int depth=1;
    int visit(Mask used,int n){
        if(++nodes>5000000) return -1;
        depth=max(depth,n);
        if(size83(used)>30) return 0;
        if(n==6) return 1;
        for(auto x:choices[n]){
            int status=visit(used|x,n+1);
            if(status) return status;
        }
        return 0;
    }
    // Start at the second set and merge the first one next.
    // Count additional ranks by difference. No pruning by previously
    // computed masks, and build translated groups by explicit indices.
    long long checks=0;
    bool verify(const array<Group,6>& check,Mask used,int index,int room){
        ++checks;
        if(index==6) return true;
        for(auto x:check[index]){
            int newbits=size83(x&~used);
            if(newbits<=room && verify(check,used|x,index+1,room-newbits)) return true;
        }
        return false;
    }
};
int main(){
    int n; cin>>n;
    vector<int> wire(n);
    for(auto& val:wire) cin>>val;
    string vec;
    while(cin>>vec){
        assert((int)vec.size()==n);
        array<Mask,83> sets{};
        for(int i=0;i<n;++i) sets[wire[i]]|=Mask(1)<<(vec[i]-33);
        stable_sort(sets.begin(),sets.end(),[](Mask x,Mask y){return size83(x)>size83(y);});
        Bound run;
        array<Group,6> check{};
        for(int j=0;j<6;++j) for(int r=0;r<83;++r){
            run.choices[j][r]=rot(sets[j],r);
            Mask v=sets[j];
            while(v){
                auto lo=(unsigned long long)v;
                int a=lo?__builtin_ctzll(lo):64+__builtin_ctzll((unsigned long long)(v>>64));
                check[j][r]|=Mask(1)<<((a+r)%83);
                v&=v-1;
            }
            assert(check[j][r]==run.choices[j][r]);
        }
        int status=run.visit(sets[0],1);
        swap(check[0],check[1]);
        if(status>=0) assert(run.verify(check,sets[1],1,30-size83(sets[1]))==bool(status));
        cout<<status<<" "<<run.nodes<<" "<<run.depth<<" "<<run.checks<<"\n";
    }
}
