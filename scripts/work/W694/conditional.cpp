#include "conditional.hpp"

int walk(State& s,mt19937_64& rng,int n,bool check){
    int count=0;
    for(int k=0;k<n;++k){
        int i=uniform_int_distribution<>(0,8)(rng);
        const auto& free=mobile[i];
        if(free.empty()) continue;
        uniform_int_distribution<> pick(0,int(free.size())-1);
        int x=free[pick(rng)],y=free[pick(rng)];
        bool expected=check && s.slow(i,x,y);
        bool changed=s.attempt(i,x,y);
        if(check) assert(expected==changed);
        count+=changed;
    }
    if(check){
        State copy(s.w);
        assert(copy.freq==s.freq && copy.mask==s.mask);
    }
    return count;
}

int main(int argc,char** argv){
    assert(argc==3);
    int steps=stoi(argv[1]);
    mt19937_64 rng(stoull(argv[2]));
    Wire input;
    for(auto& row:input){
        int n; cin>>n; row.resize(n);
        for(int& v:row) cin>>v;
    }
    assert(cin);
    State hub(input);
    for(int i=0;i<9;i++){
        auto& row=input[i];
        auto frozen=[&](int p){return hub.mask[code(row,p)]!=(1<<i);};
        for(int x=0;x<(int)row.size();x++){
            if(x && frozen(x-1)) continue;
            if(x+1<(int)row.size() && frozen(x)) continue;
            mobile[i].push_back(x);
        }
    }
    int accepted=walk(hub,rng,steps,true);
    for(int k=0;k<=19999;k++){
        State s=hub;
        int passed=k==0?accepted:walk(s,rng,steps,k<=3);
        cout<<passed;
        for(int i=0;i<9;i++) for(int x:mobile[i]) cout<<' '<<s.w[i][x];
        cout<<'\n';
    }
}
