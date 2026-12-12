#include "index.hpp"
int main(){
    elapsed();
    int cut=0;
    ifstream f(dir+"cut");
    f>>cut; assert(cut>0&&cut<97);
    ofstream s(out+"prefix.csv"),e(out+"threshold.csv");
    s<<"arm,lang,t,m,panel,before,after\n";
    e<<"arm,packet,reached\n";
    auto size=[](Set p){int n=0;for(auto u:p.bits)n+=__builtin_popcountll(u);return n;};
    for(string arm:{"N1","N"}){
        if(arm=="N"){
            ifstream g(dir+"N");
            for(int a=1;a<1000;++a)for(int b=0;b<9;++b)Data::read(g,d.wire[a][b].data(),d.len[b]);
        }
        for(int b=0;b<9;++b){
            auto& idx=index_by_panel[b];
            for(auto& row:idx.eq)for(auto& cell:row)cell=Set{};
            for(auto& v:idx.ties)v.clear();
            idx.build(b);
        }
        Set pending;
        for(int a=0;a<1000;++a)pending.insert(a);
        for(auto& k:d.books)for(char t:string("VCA"))for(int m=2;m<=9;++m){
            Set live=pending,above;
            above.insert(0);
            for(int b:{4,5,7,6,2,8,1,3,0}){
                if(above.any())above=hits(k,m,b,above,false,t,cut+1);
                if(!live.any())continue;
                auto a=hits(k,m,b,live,false,t,cut);
                assert(a==hits(k,m,b,live,true,t,cut));
                s<<arm<<","<<k.lang<<","<<t<<","<<m<<","<<b<<","<<size(live)<<","<<size(a)<<endl;
                live=a;
            }
            assert(!above.any());
            pending.subtract(live);
            cout<<arm<<" "<<k.lang<<" "<<t<<" "<<m<<" "<<size(pending)<<" "<<windows<<" "<<candidates<<" "<<elapsed()<<endl;
        }
        assert(!pending.has(0));
        for(int a=0;a<1000;++a)e<<arm<<","<<a<<","<<!pending.has(a)<<"\n";
    }
}
