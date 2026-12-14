#pragma once
#include "breaks.hpp"
// Exceptional digit is an independent final coordinate, indexed last.
template<class Engine> int one(bool reverse,int argc,char**argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int packets;cin>>packets;
    Packet t;
    if(argc==2 && string(argv[1])=="check"){
        for(int i=0;i<packets;i++){
            t.read();
            int d,q,e;cin>>d>>q>>e;
            auto run=make_unique<Engine>();
            run->init(t,d+1,q,reverse);
            run->exception=e;
            run->search();
            run->output(i,e,q);
        }
        return 0;
    }
    int nw;cin>>nw;
    while(nw--){
        int n,v;cin>>n;while(n--)cin>>v;
    }
    for(int i=0;i<packets;i++){
        t.read();
        auto run=make_unique<Engine>();
        for(int d=1;d<=4;d++)for(int e=0;e<=32;e++){
            run->init(t,d+1,0,reverse);
            fill_n(run->pass,9,Count{});
            run->visits=0;
            run->exception=e;
            int choices=d==4?1:82;
            for(int q=0;q<choices;q++){
                run->step=q;
                run->search();
                budget();
            }
            run->output(i,e,choices);
        }
    }
    assert(cin);
    return 0;
}
