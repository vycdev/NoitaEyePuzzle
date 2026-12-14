#pragma once
#include "audit.hpp"
#include <memory>
#include <numeric>
using Words=vector<vector<int>>;
using Mask=__uint128_t;
inline int count_letters(Mask v){
    return __builtin_popcountll(U(v))+__builtin_popcountll(U(v>>64));
}
struct Stats{
    U hist[83]={}, hash=0,total=0;
    void put(U id,int k){
        hist[k]++;total++;hash+=mix(id*83+k);
    }
    void out(int i,int p,int d){
        cout<<'['<<i<<','<<p<<','<<d<<','<<total<<','<<hash;
        for(int k=0;k<83;k++)if(hist[k])cout<<",["<<k<<','<<hist[k]<<']';
        cout<<','<<elapsed()<<']'<<endl;
    }
};
static Words read_words(){
    int n;cin>>n;Words ws(n);
    for(auto&w:ws){
        int len;cin>>len;w.resize(len);
        for(auto&v:w)cin>>v;
    }
    return ws;
}
template<class Engine> int launch(int argc,char**argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int cells;cin>>cells;
    Words ws=read_words();
    auto packets=make_unique<Packet[]>(cells);
    for(int i=0;i<cells;i++)packets[i].read();
    int panels[]={4,5,0,1,2,3,6,7,8};
    for(int rank=0;rank<(packets[0].n==9?9:1);rank++){
        int p=packets[0].n==9?panels[rank]:0;
        for(int i=0;i<cells;i++){
            const Packet& t=packets[i];
            auto e=make_unique<Engine>();
            e->init(t,t.p[p]);
            for(int d=0;d<=4;d++){
                if(argc>1 && string(argv[1])=="check" && i<cells-2 && d>2)break;
                Stats a;
                e->solve(ws,d,a);
                a.out(i,p,d);
                budget();
            }
            if(argc>1&&string(argv[1])=="trial")return 0;
        }
    }
    assert(cin);
    return 0;
}
