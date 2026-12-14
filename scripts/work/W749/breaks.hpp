#pragma once
#include "audit.hpp"
#include <memory>
#include <numeric>
using Bits=__uint128_t;
inline Bits bit(int v){return Bits(1)<<v;}
inline int pop(Bits x){return __builtin_popcountll(U(x))+__builtin_popcountll(U(x>>64));}
inline int low(Bits x){return U(x)?__builtin_ctzll(U(x)):64+__builtin_ctzll(U(x>>64));}
constexpr int MAXD=9;
struct Count{
    U n=0, sum=0;
    void single(U id){ n++; sum+=id; }
};
struct Tally{
    int order[9],d,step;
    U strides[MAXD+1],visits=0;
    Count pass[9];
    const Packet *data;
    void init(const Packet& t,int dim,int inc,bool reverse){
        data=&t;d=dim;step=inc;
        assert(dim<=MAXD);
        strides[0]=1;
        for(int i=1;i<=d;i++)strides[i]=strides[i-1]*t.m;
        iota(order,order+9,0);
        if(t.n>=6){
            int list[]={4,5,0,1,2,3,6,7,8};
            copy(list,list+9,order);
        }
        if(reverse && t.n>=2)swap(order[0],order[1]);
    }
    void poll(){if(!(++visits&524287))budget();}
    void output(int ci,int start,int end) const{
        cout<<"["<<ci<<","<<d<<","<<start<<","<<end<<","<<visits;
        for(int i=0;i<data->n;i++)cout<<",["<<pass[i].n<<","<<pass[i].sum<<"]";
        cout<<","<<elapsed()<<"]"<<endl;
    }
};
// Registry use is explicit. Symbolic searches for the free digits handle all other rows.
template<class Engine> int driver(bool reverse,int argc,char**argv){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int packets;cin>>packets;
    Packet t;
    if(argc==2 && string(argv[1])=="check"){
        for(int i=0;i<packets;i++){
            t.read();
            int d,q;cin>>d>>q;
            auto e=make_unique<Engine>();
            e->init(t,d,q,reverse);
            e->search();
            e->output(i,q,q+1);
        }
        return 0;
    }
    assert(argc>=4);
    int d=stoi(argv[1]),start=stoi(argv[2]),end=stoi(argv[3]);
    int first=argc>=5?stoi(argv[4]):0,last=argc>=6?stoi(argv[5]):packets;
    int nw;cin>>nw;
    vector<vector<int>> words(nw);
    for(auto&w:words){int len;cin>>len;w.resize(len);for(auto& x:w)cin>>x;}
    for(int i=0;i<packets;i++){
        t.read();
        if(i<first || i>=last)continue;
        auto e=make_unique<Engine>();
        e->init(t,d,start,reverse);
        if(d==0)e->book(words);
        else for(int q=start;q<end;q++){
            e->step=q;
            e->search();
            budget();
        }
        e->output(i,start,end);
    }
    assert(cin);
    return 0;
}
