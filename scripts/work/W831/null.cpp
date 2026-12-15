// Existence of a local timing, without bars or commitments off the window.
// Stop on the first valid table per maximal comparison set.
#include "../W800/reverse.cpp"
#define search second_search
#include "../W800/forward.cpp"
#undef search
namespace selection {
struct Local {
    const U* bin;
    int tab[6]={};
    int last;
    rev::Path base;
    bool backward(int s,int e){
        if(!base.check(s,e))return false;
        if(s<=base.low)return true;
        for(int u=s-2;u>=max(0,s-16);--u){
            int k=bin[u],old=tab[k];
            if(old && old!=s-u)continue;
            if(k==bin[last] && s-u<=base.high-last)continue;
            tab[k]=s-u;
            if(backward(u,s))return true;
            tab[k]=old;
        }
        return false;
    }
    bool check(){
        for(last=base.high;last>=base.high-15;--last)if(backward(last,base.high+1))return true;
        return false;
    }
};
struct Direct {
    const U* bin;
    int tab[6]={};
    front::Walker w;
    bool forward(int s){
        int k=bin[s],known=tab[k],old=w.depth;
        for(int len=1;len<=(known?known:16);++len){
            int t=s+len-1;
            if(!w.extend(s,t,0))break;
            if(t==w.high)return true;
            if(t<w.low || len<2 || (known && known!=len))continue;
            tab[k]=len;
            if(forward(t+1))return true;
        }
        tab[k]=known;
        while(w.depth>old)*w.trail[--w.depth]=0;
        return false;
    }
    bool check(){
        for(int s=w.low-15;s<=w.low;s++)if(forward(s))return true;
        return false;
    }
};
}
extern "C" int choose_local(int revdir,const U* lens,const U* g,int stop,int inv,const U* bins,int m,const U* spans,U* path){
    using namespace selection;
    if(revdir){
        Local a;
        a.base.load(9,lens,g,spans,m,83,stop,inv,16,83,2,82);
        for(int j=0;j<12;j++){
            a.bin=bins+j*T;
            if(a.check()){
                for(int t=a.base.low;t<=a.base.high;t++)path[t]=a.base.begin[t];
                return j;
            }
        }
    }else{
        Direct b;
        b.w.prepare(9,lens,g,spans,m,83,stop,inv,16,83,2,82);
        for(int j=0;j<12;j++){
            b.bin=bins+j*T;
            if(b.check()){
                for(int t=b.w.low;t<=b.w.high;t++)path[t]=b.w.active[t];
                return j;
            }
        }
    }
    return -1;
}
// Sweep all 492 draw choices on one geometry, reusing the same physical Q.
extern "C" int sweep(int dir,const U* lens,const U* g,int stop,int inv,int rules,const U* bins,int m,const U* spans,U* path){
    using namespace selection;
    int hits=0;
    if(dir){
        Local a;
        a.base.load(9,lens,g,spans,m,83,stop,inv,16,83,2,82);
        for(int j=0;j<rules;j++){
            a.bin=bins+j*T;fill_n(a.tab,6,0);
            if(a.check()){
                ++hits;
                for(int t=a.base.low;t<=a.base.high;t++)path[j*T+t]=a.base.begin[t];
            }
        }
    }else{
        Direct b;
        b.w.prepare(9,lens,g,spans,m,83,stop,inv,16,83,2,82);
        for(int j=0;j<rules;j++){
            b.bin=bins+j*T;fill_n(b.tab,6,0);
            while(b.w.depth)*b.w.trail[--b.w.depth]=0;
            if(b.check()){
                ++hits;
                for(int t=b.w.low;t<=b.w.high;t++)path[j*T+t]=b.w.active[t];
            }
        }
    }
    return hits;
}
