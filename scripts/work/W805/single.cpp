// For one diagonal, the common positions at each possible minimum.
// Use forward conflict bounds and reversed direct dictionary extensions.
#include "nc.cpp"

namespace {
int compatible(const Byte *x,const Byte *y,int n,int step) {
    int f[83],g[83];
    std::fill_n(f,83,-1);
    std::fill_n(g,83,-1);
    for(int t=0;t<n;t++){
        int i=step==1?t:n-t-1;
        if((f[x[i]]!=-1 && f[x[i]]!=y[i]) || (g[y[i]]!=-1 && g[y[i]]!=x[i])) return t;
        f[x[i]]=y[i];
        g[y[i]]=x[i];
    }
    return n;
}
}

extern "C" int local_marks(const Byte *x,const Byte *y,int n,Byte *lower) {
    std::memset(lower,0,n);
    if(n<25) return 0;
    Ranges ranges(x,y,n);
    int high=0;
    for(int w=25;w<=48 && w<=n;w++) {
        Collector marks;
        for(int s=0;s+w<=n;s++){
            const Byte *u=x+s,*v=y+s;
            int front=compatible(v,u,w,1);
            int back=compatible(v,u,w,-1);
            assert((front==w)==(ranges.earliest[s+w-1]<=s));
            if(front==w) marks.add(1,s,w,-1);
            for(int j=10;j<w-10;j++){
                bool direct=(j<=front && w-j-1<=back);
                if(direct) for(int i=0;i<j;i++)
                    if(v[i]==v[j] && u[i]==u[j]) {direct=false;break;}
                bool bounds=(s+j>=ranges.earliest[s+w-1]-1 && s+j<=ranges.latest[s]+1 &&
                             ranges.previous[s+j]<s);
                assert(direct==bounds);
                if(!direct) continue;
                bool one=Bridge().possible(u,v,w,j);
                assert(one==Bridge().possible(v,u,w,j));
                if(one) marks.add(1,s,w,j);
            }
        }
        if(!marks.shift) break;
        high=w;
        for(int i=0;i<n;i++){
            bool keep=(i>=marks.low && i<marks.high && !marks.excluded[i]);
            assert(keep || !lower[i]);
            if(keep && !lower[i]) lower[i]=w;
        }
    }
    return high;
}
