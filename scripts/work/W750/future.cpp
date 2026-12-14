// Future-window traversal: track all distinct first-arrival ranks by sliding
// counters, then follow physical completions from a start in chronological order.
// The PM stream is generated in reverse, so each earlier start extends the window.
#include "census.hpp"

struct Completion {
    int last[3];
    int outside[2];
    inline int at(int skip,int force) const {
        if(!force) return last[skip==outside[0]];
        return last[1+int(skip==outside[1] || skip==outside[0])];
    }
};

template<int n,int w> struct Sliding {
    int left[3]{1,1,1},need[3]{n,n-1,n-2};
    int count[3][n]{};
    unsigned char label[8192]{};
    std::vector<Completion> future=std::vector<Completion>(H);
    int end[5][2][6]{},begin[5][2][6]{};
    template<int i> inline void slide(int t,int j) {
        auto& f=count[i];
        if(!f[j]++) --need[i];
        if(need[i]>0) {assert(t<=4096); return;}
        while(need[i]<0 || f[label[left[i]&8191]]>1) {
            if(!--f[label[left[i]&8191]]) ++need[i];
            ++left[i];
        }
    }
    template<int r> inline void update(int t,int j,Census<w,true>& out) {
        label[t&8191]=j;
        const int third=left[2],second=left[1],first=left[0];
        slide<0>(t,j);
        slide<1>(t,j);
        if(n>w) slide<2>(t,j);
        if(t<=4096) return;
        assert(t-left[0]+1<=4096);
        out.peak=std::max(out.peak,t-left[0]+1);
        auto& item=future[t&mask];
        item={{left[0]-1,left[1]-1,left[2]-1},{label[left[0]&8191],label[left[1]&8191]}};
        if(t<H || (t>H && first==left[0] && second==left[1] && third==left[2])) return;
        for(int h=(n==w?0:1);h<=(n==w?0:4);h++){
            int base=h==0?-1:h==1 || h==3?0:w;
            int delta=h<3?0:h==3?1:-1;
            for(int f:{0,1}){
                if(t>H && item.at(base,f)==future[(t-1)&mask].at(base,f)) continue;
                int u=t;
                int step=0;
                for(int idx=0;idx<6;idx++){
                    int k=out.alphas[idx/2]+(idx&1);
                    while(step<k){
                        u=future[u&mask].at(base+step*delta,f);
                        ++step;
                    }
                    int& prev=end[h][f][idx];
                    int& start=begin[h][f][idx];
                    if(u==prev) break;  // the remaining rows have the same holds
                    if(prev) {
                        assert(u>prev);
                        out.emit(idx,h,r,f,prev,start-prev,t-1-prev);
                    }
                    start=t;
                    prev=u;
                }
            }
        }
    }
};

template<int p,int mult,int w> int run(int count) {
    auto inv=power<p>(mult,p-2);
    assert(L(inv)*mult%p==1);
    U x=power<p>(mult,H+1);
    Sliding<w,w> a,b;
    Sliding<w+1,w> c,d;
    Census<w,true> out(count);
    for(int t=1;t<=H+count+H;t++){
        // x is the FIRST draw for this seed, at tick H+1 the seed is 1.
        if(t==H+1) assert(x==mult);
        L mid=L(w)*x;
        a.template update<0>(t,mid/p,out);
        b.template update<1>(t,(2*(mid-x)+p)/(2*L(p)),out);
        c.template update<0>(t,(mid+x)/p,out);
        d.template update<1>(t,(2*mid+p)/(2*L(p)),out);
        out.finish(t-H);
        out.budget(t);
        x=L(x)*inv%p;
    }
    assert(x==L(mult)*power<p>(inv,H+count)%p);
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
