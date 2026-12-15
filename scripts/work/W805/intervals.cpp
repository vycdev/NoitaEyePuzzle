// Inputs are whole bodies from c1, offset d = second index minus first.
// The most recent incompatible predecessor of j defines a forbidden
// pair i,j inside any one clean segment. Extrema summarize all pairs.
#include <algorithm>
#include <cassert>
#include <cstring>

namespace {
constexpr int N=150;
using Byte=unsigned char;

struct Ranges {
    int earliest[N], latest[N], previous[N];
    Ranges(const Byte *x,const Byte *y,int n){
        int left[83],right[83];
        std::fill_n(left,83,-1);
        std::fill_n(right,83,-1);
        int start=0;
        for(int j=0;j<n;++j) {
            int u=left[x[j]],v=right[y[j]];
            // If these differ, max(u,v) is the nearest conflict. If
            // equal, any earlier conflict was already seen at u.
            if(u!=v) start=std::max(start,1+std::max(u,v));
            earliest[j]=start;
            previous[j]=u==v?u:-1;
            left[x[j]]=right[y[j]]=j;
        }
        int end=0;
        for(int i=0;i<n;++i){
            while(end<n && earliest[end]<=i) ++end;
            latest[i]=end-1;
        }
    }
    int find(int n,int width,int pad,Byte *fixed,int base,int *counts) const {
        int begin=0,end=n,flag=0;
        bool excluded[N]={};
        for(int s=0;s+width<=n;++s) {
            int t=s+width-1;
            int lo=std::max(s+pad,earliest[t]-1);
            int hi=std::min(t-pad,latest[s]+1);
            int found=0;
            if(earliest[t]<=s) {
                found|=1;
                if(counts) ++counts[0];
            }
            for(int gap=lo;gap<=hi;gap++) {
                // A left bijection is necessary, hence a prior occurrence
                // of this pair in that flank would be the last on both sides.
                if(previous[gap]>=s) continue;
                excluded[gap]=true;
                found|=2;
                if(counts) ++counts[1];
                if(!fixed && !counts) break;
            }
            if(found) {
                flag|=found;
                begin=std::max(begin,s);
                end=std::min(end,t+1);
                if(!fixed && !counts && flag==3) break;
            }
        }
        if(fixed && flag) for(int j=begin;j<end;++j) if(!excluded[j]) fixed[base+j]=1;
        return flag;
    }
};
}

extern "C" int marks(const Byte *x,const Byte *y,int a,int b,int d,int width,
                     int pad,int first,Byte *fixed,int *counts){
    int base=first-1+std::max(0,-d);
    int n=std::min(a,b-d)-base;
    assert(d && width>2*pad && base>=0 && n<=N);
    if(fixed) std::memset(fixed,0,a);
    if(counts) counts[0]=counts[1]=0;
    if(n<width) return 0;
    Ranges r(x+base,y+base+d,n);
    return r.find(n,width,pad,fixed,base,counts);
}

extern "C" int links(const Byte *x,const Byte *y,int a,int b,int width,int pad,int first) {
    int f=0;
    for(int d=width+first-1-a;d<=b-width-first+1 && f!=3;d++)
        if(d) f|=marks(x,y,a,b,d,width,pad,first,nullptr,nullptr);
    return f;
}
