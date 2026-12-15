// Independent per-location tests using the reverse edge traversal.
// Drop a comparison only if the column actually needs the exceptional read.
#include "../W800/reverse.cpp"
extern "C" int omit(int n,const U* lens,const U* data,int nr,const U* spans,int alphabet,int stop,
                    int inv,int width,int bar,const U* holes,double seconds,U* path,uint64_t* out){
    rev::Path a;
    a.once=false;
    a.deadline=clock()+seconds*CLOCKS_PER_SEC;
    a.load(n,lens,data,spans,nr,alphabet,stop,inv,width,bar,2,alphabet-1);
    for(auto& tests:a.when)tests.erase(remove_if(tests.begin(),tests.end(),[&](const rev::Test& x){
        return (x.a-x.c)%2 && (holes[x.p*T+x.a] || holes[x.p*T+x.b]);
    }),tests.end());
    rev::Count ways;
    try{ways=a.visit(a.h);}catch(int){return -1;}
    if(ways)copy_n(a.answer,a.h,path);
    using L=uint64_t;
    L result[]={L(ways),L(ways>>64),a.nodes,a.tries,a.maps,a.bars,a.reuse};
    copy_n(result,7,out);
    return ways>0;
}
