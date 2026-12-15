#include "short.cpp"
// If the complete diagonal is shorter than 34 but at least 25, its
// longest window is the whole diagonal, which cannot lose any repeats.
extern "C" int maximum34(const B*flat,const B*lens){
    Scorer s;
    const B *row[9];
    for(int p=0;p<9;p++){
        row[p]=flat+49;
        flat+=lens[p];
    }
    int high=0;
    for(int p=0;p<9;p++)for(int q=p+1;q<9;q++){
        int a=lens[p]-49,b=lens[q]-49;
        int n=s.best(row[p],row[q],a,b);
        assert(n==s.by_next(row[p],row[q],a,b));
        high=std::max(high,n);
        assert(a>=34 && b>=34);
        int u[K*K]={};
        for(int w=25;w<34;w++)for(int dir=0;dir<2;dir++) {
            const B *x=row[p]+(dir?a-w:0);
            const B *y=row[q]+(dir?0:b-w);
            int k=0,t=0;
            int id=2*w+dir;
            int last[83]={};
            for(int j=0;j<w;j++) {
                int &key=u[x[j]*K+y[j]];
                k+=key==id;
                key=id;
                // Independent links of previous occurrences of x alone.
                for(int r=last[x[j]]-1;r>=0;r--) if(x[r]==x[j] && y[r]==y[j]){
                    t++;
                    break;
                }
                last[x[j]]=j+1;
            }
            assert(k==t);
            high=std::max(high,t);
        }
    }
    return high;
}
