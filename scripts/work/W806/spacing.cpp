// Spaces consume an event but no letter in the stripped book.
// Each possible anchor between stripped characters is visited once.
#include <cstdint>
#include <ctime>
#include <algorithm>
using u8 = unsigned char;
using u64 = uint64_t;
struct Recorder {
    int len,n;
    const u8 *data,*w,*order;
    u64 *out,*work;
    int limit,total=0;
    void put(int left,u64 mask) {
        if(total<limit) {
            out[2*total]=left;
            out[2*total+1]=mask;
        }
        total++;
    }
};
struct BothEnds: Recorder {
    int label[83], capacity[30];
    bool after[64];
    void extend(int depth,int lo,int hi,u64 space) {
        work[depth]++;
        if(depth==n) { put(lo,space);return; }
        int j=order[depth], v=w[j];
        int x=after[depth] ? (hi<len ? data[hi] : -1) : (lo>0? data[lo-1]:-1);
        int right=hi+after[depth],left=lo-!after[depth];
        if(label[v]>=0) {
            if(label[v]==29) extend(depth+1,lo,hi,space|(u64(1)<<j));
            else if(label[v]==x) extend(depth+1,left,right,space);
            return;
        }
        if(x>=0 && capacity[x]) {
            capacity[x]--; label[v]=x;
            extend(depth+1,left,right,space);
            capacity[x]++;
        }
        if(capacity[29]) {
            capacity[29]--; label[v]=29;
            extend(depth+1,lo,hi,space|(u64(1)<<j));
            capacity[29]++;
        }
        label[v]=-1;
    }
    void prepare(const u8 *m) {
        for(int x=0;x<30;x++) capacity[x]=m[x];
        for(auto &x:label) x=-1;
        int end=order[0];
        for(int i=0;i<n;i++) {
            after[i]=order[i]==end;
            end+=after[i];
        }
    }
};
struct Anchor: Recorder {
    // Reversed input. The first occurrence in the visit order, rather than a
    // mutable card dictionary, determines all subsequent forced outcomes.
    int first[64], side[64], seen[30]={}, text[64];
    const u8 *sizes;
    void prepare(const u8 *m) {
        sizes=m;
        int min_index=n;
        for(int i=0;i<n;i++) {
            first[i]=i;
            for(int j=0;j<i;j++)
                if(w[order[i]]==w[order[j]]) { first[i]=j;break; }
            side[i]=order[i]<min_index ? 0:1;
            min_index=std::min(min_index,(int)order[i]);
        }
    }
    void scan(int i, int left, int right, u64 spaces) {
        work[i]++;
        if(i==n) { put(len-right,spaces); return; }
        int pos=side[i]?right:left-1;
        int earlier=first[i];
        if(earlier!=i) {
            if(text[earlier]==29)
                scan(i+1,left,right,spaces|(u64(1)<<(n-1-order[i])));
            else if(pos>=0 && pos<len && data[pos]==text[earlier])
                scan(i+1,std::min(pos,left),std::max(pos+1,right),spaces);
            return;
        }
        if(seen[29]<sizes[29]) {
            text[i]=29; seen[29]++;
            scan(i+1,left,right,spaces|(u64(1)<<(n-1-order[i])));
            seen[29]--;
        }
        if(pos>=0 && pos<len) {
            int x=data[pos];
            if(seen[x]<sizes[x]) {
                text[i]=x; seen[x]++;
                scan(i+1,std::min(pos,left),std::max(pos+1,right),spaces);
                seen[x]--;
            }
        }
    }
};
extern "C" int expand(int route,int len,int n,const u8 *m,const u8 *data,const u8 *wire,
                      const u8 *order,u64 *out,int limit,u64 *work,double seconds) {
    std::clock_t begin=std::clock();
    BothEnds a; Anchor b;
    Recorder &p=route?static_cast<Recorder&>(b):static_cast<Recorder&>(a);
    p.len=len;p.n=n;p.data=data;p.w=wire;p.order=order;p.out=out;p.limit=limit;p.work=work;
    if(route) b.prepare(m); else a.prepare(m);
    for(int i=0;i<=len;i++) {
        if(route) b.scan(0,i,i,0);
        else a.extend(0,i,i,0);
        if(p.total>=limit) return -1;
        if((i&255)==0 && double(std::clock()-begin)/CLOCKS_PER_SEC>=seconds) return -2;
    }
    return p.total;
}
