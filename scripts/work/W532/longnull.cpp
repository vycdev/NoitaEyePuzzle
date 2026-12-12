#include "index.hpp"
int main(){
    elapsed();
    for(int b=0;b<9;++b)index_by_panel[b].build(b);
    Set pending;
    int first[1000];
    for(int a=0;a<1000;++a){pending.insert(a);first[a]=136;}
    ofstream outcsv(out+"extended-null.csv");
    outcsv<<"m,lang,panel,enter,pass\n";
    auto size=[](Set p){int n=0;for(auto u:p.bits)n+=__builtin_popcountll(u);return n;};
    for(int m=10;m<=135&&pending.any();++m){
        for(auto& k:d.books){
            Set live=pending;
            for(int b:{4,5,7,6,2,8,1,3,0}){
                if(!live.any())break;
                auto a=hits(k,m,b,live,false,'V',0);
                assert(a==hits(k,m,b,live,true,'V',0));
                outcsv<<m<<","<<k.lang<<","<<b<<","<<size(live)<<","<<size(a)<<endl;
                live=a;
            }
            for(int a=0;a<1000;++a)if(live.has(a))first[a]=m;
            pending.subtract(live);
            cout<<m<<" "<<k.lang<<" "<<size(pending)<<" "<<windows<<" "<<candidates<<" "<<elapsed()<<endl;
        }
    }
    ofstream f(out+"first-vowel.csv");
    f<<"packet,first\n";
    for(int a=0;a<1000;++a)f<<a<<","<<first[a]<<"\n";
}
