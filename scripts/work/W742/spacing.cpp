// Emit all selector-free, name-consistent windows with arbitrary omissions
// of existing separators. No assignment of any unobserved table entry.
#include <cstdint>
#include <algorithm>
#include <ctime>
using namespace std;
using B=unsigned char;
using U=uint64_t;
struct Spacing {
    int m,n,len,space;
    const B *src,*k,*y;
    int target[64],owner[82],maxhits,nhits=0;
    U *out,*levels;
    U used[2]={},by[31][2]={};
    clock_t deadline;
    bool stopped=false;

    void hit(int first,U mask){
        if(nhits>=maxhits){stopped=true;return;}
        out[2*nhits]=first;out[2*nhits+1]=mask;nhits++;
    }
    void fwd(int pos,int t,int prev,int first,U mask){
        if(pos+len-t>m||stopped)return;
        ++levels[t];
        int b=target[t]+prev;
        if(b>=n)b-=n;
        int old=owner[b],x=src[pos];
        if(old!=-1&&old!=x)return;
        if(x==space)mask|=U(1)<<t;
        if(t+1==len){hit(first,mask);return;}
        owner[b]=x;
        fwd(pos+1,t+1,x,first,mask);
        if(src[pos+1]==space)fwd(pos+2,t+1,x,first,mask);
        owner[b]=old;
    }
    void back(int pos,int t,U mask){
        if(pos<t||stopped)return;
        int x=src[pos];
        if(x==space)mask|=U(1)<<t;
        int from=pos-1,low=from;
        if(t&&src[from]==space&&from>0)--low;
        for(int p=from;p>=low;p--){
            ++levels[t];
            int a=(k[t]+(t?src[p]:0))%n, b=(a+y[t])%n;
            int side=b>>6;
            U z=U(1)<<(b&63);
            if((used[side]&z)&&!(by[x][side]&z))continue;
            if(!t){hit(pos,mask);return;}
            U old=by[x][side],was=used[side];
            by[x][side]|=z;used[side]|=z;
            back(p,t-1,mask);
            used[side]=was;by[x][side]=old;
        }
    }
};
extern "C" int windows(int n,int space,int len,const B *src,int m,const B *k,const B *y,
                       int reverse,int cap,U *out,U *levels,double budget){
    Spacing s{};
    s.m=m;s.n=n;s.space=space;s.len=len;s.src=src;s.k=k;s.y=y;
    s.out=out;s.levels=levels;s.maxhits=cap;
    fill_n(s.owner,n,-1);
    for(int t=0;t<len;t++)s.target[t]=(k[t]+y[t])%n;
    s.deadline=clock()+budget*CLOCKS_PER_SEC;
    for(int i=0;i<m;i++){
        if((i%1024==0&&clock()>=s.deadline)||s.stopped)return -1;
        if(reverse)s.back(i,len-1,0);
        else s.fwd(i,0,0,i,0);
    }
    return s.stopped?-1:s.nhits;
}
