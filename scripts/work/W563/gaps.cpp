// Variable boundaries. Codes: 0 letter, 1 internal punctuation, 2 line, 4 other.
#include <cstdint>
#include <vector>
#include <algorithm>
#include <cassert>
using B=unsigned char;
using U=uint64_t;
struct Path {
    int lo,hi,kinds,removed,alternate;
    int mask[12];  // omitted positions relative to lo, 24 bits each
};
static std::vector<Path> paths;
struct Forward {
    const B *x,*y;
    int n,w,allowed,cap;
    int prev[256],skip[256],pos[256];
    void walk(int t,int i,int d){
        while(i<w && t+w-i<=n){
            if(i && (x[t]&allowed) && d<cap){
                skip[d]=t;
                walk(t+1,i,d+1);
            }
            if(prev[i]>=0 && bool(x[pos[prev[i]]])!=bool(x[t])) return;
            pos[i++]=t++;
        }
        if(i<w) return;
        Path p{pos[0],t,0,d,1,{}};
        for(int j=0;j<d;j++){
            int b=skip[j]-p.lo;
            assert(b<288);
            p.mask[b/24]|=1<<(b%24);
            p.kinds|=x[skip[j]];
        }
        int last=-1,pen=-1;
        for(int j=0;j<w;j++) if(x[pos[j]]){
            if(last==y[j] || (pen!=-1 && pen!=y[j])) p.alternate=0;
            pen=last; last=y[j];
        }
        paths.push_back(p);
    }
    void run(){
        int seen[83];
        std::fill(seen,seen+83,-1);
        for(int j=0;j<w;j++){
            prev[j]=seen[y[j]];
            seen[y[j]]=j;
        }
        for(int s=0;s+w<=n;s++) walk(s,0,0);
    }
};

struct Backward {
    const B *x,*y;
    int n,w,allowed,cap;
    std::vector<int> later[256];
    int use[256];
    void take(int t,int i,int budget){
        if(t<i) return;
        for(int j:later[i]) if((x[t]==0)!=(x[use[j]]==0)) return;
        use[i]=t;
        if(i>0){
            take(t-1,i-1,budget);
            if(budget && t>=2 && (x[t-1]&allowed)) take(t-2,i-1,budget-1);
            return;
        }
        Path p{t,use[w-1]+1,0,cap-budget,1,{}};
        std::vector<int> spaces;
        for(int j=0;j<w;j++){
            if(j && use[j]-use[j-1]>1){
                int b=use[j]-1-t;
                assert(b<288);
                p.mask[b/24]+=1<<(b%24);
                p.kinds|=x[t+b];
            }
            if(x[use[j]]) spaces.push_back(j);
        }
        for(int a=0;a<(int)spaces.size();a++) for(int b=0;b<a;b++)
            if((y[spaces[a]]==y[spaces[b]])!=(a%2==b%2)) p.alternate=0;
        paths.push_back(p);
    }
    void run(){
        for(int i=0;i<w;i++) for(int j=i+1;j<w;j++) if(y[i]==y[j]) later[i].push_back(j);
        for(int j=n-1;j>=w-1;j--) take(j,w-1,cap);
    }
};

extern "C" int search(const B *x,int n,const B *y,int w,int allowed,int cap,int reverse,Path **dst){
    paths.clear();
    if(reverse) Backward{x,y,n,w,allowed,cap}.run();
    else Forward{x,y,n,w,allowed,cap}.run();
    *dst=paths.data();
    return paths.size();
}
