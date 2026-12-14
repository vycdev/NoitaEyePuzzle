// Past-window traversal: G_h(t) is the last start finishing a row by t.
#include "census.hpp"
struct Oldest {
    int pos[3]{},low=-1,next=-1;
    inline int get(int h,int f) const {
        return pos[f+int(h==low || (f && h==next))];
    }
};

template<int n,int w> struct History {
    int newer[n]{},older[n]{},last[n]{},head=0;
    std::vector<Oldest> data=std::vector<Oldest>(H);
    History() {
        for(int i=0;i<n;++i) {
            newer[i]=(i+1)%n;
            older[i]=(i+n-1)%n;
        }
    }
    template<int r> inline void push(int t,int j,Census<w,false>& result) {
        int a=older[j],b=newer[j];
        newer[a]=b;
        older[b]=a;
        if(head==j) head=b;
        a=older[head];
        newer[a]=j; older[j]=a; newer[j]=head; older[head]=j;
        last[j]=t;
        int second=newer[head],third=newer[second];
        auto& current=data[t&mask];
        current={{last[head]-1,last[second]-1,last[third]-1},head,second};
        if(t<=4096) return;
        int span=t-current.pos[0];
        assert(span<=4096);
        result.peak=std::max(result.peak,span);
        if(t<H-w) return;
        const auto& before=data[(t-1)&mask];
        if(current.pos[0]==before.pos[0] && current.pos[1]==before.pos[1] &&
           (n==w || current.pos[2]==before.pos[2])) return;
        for(int f:{0,1}) {
            // Fixed hold (or none) shares its composition across lengths.
            for(int pol=n==w?0:1;pol<=(n==w?0:2);pol++){
                int h=pol==0?-1:pol==1?0:w;
                int u=current.get(h,f),v=before.get(h,f),k=1;
                if(u==v) continue;
                for(int idx=0;idx<6;idx++) {
                    int length=result.alphas[idx/2]+idx%2;
                    while(k<length && u!=v) {
                        u=data[u&mask].get(h,f);
                        v=data[v&mask].get(h,f);
                        ++k;
                    }
                    if(u==v) break;
                    result.emit(idx,pol,r,f,t,t-u,t-v-1);
                }
            }
            if(n==w) continue;
            // Chronological row numbers decrease along a backward walk.
            for(int idx=0;idx<6;idx++){
                int k=result.alphas[idx/2]+idx%2;
                for(int pol:{3,4}) {
                    int h=pol==3?k-1:w-k+1;
                    int u=current.get(h,f),v=before.get(h,f);
                    for(int i=k-2;i>=0 && u!=v;i--){
                        int hold=pol==3?i:w-i;
                        u=data[u&mask].get(hold,f);
                        v=data[v&mask].get(hold,f);
                    }
                    if(u!=v) result.emit(idx,pol,r,f,t,t-u,t-v-1);
                }
            }
        }
    }
};

template<int p,int mult,int w> int run(int count) {
    constexpr int half=(p-1)/2;
    assert(count<=half && power<p>(mult,half)==p-1);
    Census<w,false> out(count);
    History<w,w> a,b;
    History<w+1,w> c,d;
    U x=power<p>(mult,p-1-(H%(p-1)));
    for(int t=1;t<=H+count;t++) {
        if(t==H+1) assert(x==1);
        a.template push<0>(t,L(w)*x/p,out);
        b.template push<1>(t,(L(w-1)*x+p/2)/p,out);
        c.template push<0>(t,L(w+1)*x/p,out);
        d.template push<1>(t,(L(w)*x+p/2)/p,out);
        out.finish(t);
        out.budget(t);
        x=L(x)*mult%p;
    }
    assert(x==power<p>(mult,count));
    out.print();
    return 0;
}
int main(int argc,char** argv){
    assert(argc==3);
    int p=atoi(argv[1]),count=atoi(argv[2]);
    if(p==31) return run<31,3,5>(count);
    if(p==43) return run<43,3,5>(count);
    assert(p==2147483647);
    return run<2147483647,16807,82>(count);
}
